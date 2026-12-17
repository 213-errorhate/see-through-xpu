"""Run local See-through on Intel XPU or NVIDIA CUDA, optionally binding the result."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import re
import shutil
from collections import deque

root = Path(__file__).resolve().parent
repo = root / "see-through-main"
models = root / ".tools" / "models"
device = os.environ.get("SEE_THROUGH_DEVICE", "xpu").lower()
if device not in ("xpu", "cuda"):
    raise ValueError("SEE_THROUGH_DEVICE must be xpu or cuda")
label = "NVIDIA CUDA" if device == "cuda" else "Intel XPU"
python = root / ".tools" / device / "Scripts" / "python.exe"


def bind(psd):
    os.environ.setdefault("PSD2LIVE_APP", str(root / ".tools/portable"))
    sys.path.insert(0, str(root / ".tools/pipeline/stack"))
    import pipeline
    pipeline.run_from_psd(str(psd), str(psd.parent), on_log=print)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", nargs="?", type=Path, default=repo / "common/assets/test_image.png")
    parser.add_argument("--resolution", type=int, default=768)
    parser.add_argument("--steps", type=int, default=30)
    parser.add_argument("--rig", action="store_true", help="Run psd2live after PSD export")
    args = parser.parse_args()
    if not args.image.is_file():
        parser.error(f"Missing image: {args.image}")
    if args.image.suffix.lower() == ".psd":
        if not args.rig:
            parser.error("Pass --rig to bind a layered PSD.")
        bind(args.image.resolve())
        return
    output = root / "output"
    output.mkdir(exist_ok=True)
    job = Path(tempfile.mkdtemp(dir=output, prefix=device+"-"))
    psd = split_image(args.image, job, args.resolution, args.steps)
    print(psd, flush=True)
    if args.rig:
        bind(psd)


def model_paths():
    paths = {}
    for folder in ("layerdiff3d", "marigold"):
        directory = models / folder
        if not (directory / "model_index.json").exists():
            candidates = list(directory.glob("*/model_index.json"))
            if len(candidates) == 1:
                directory = candidates[0].parent
        paths[folder] = directory
        for name in ("model_index.json", "unet/diffusion_pytorch_model.safetensors"):
            path = directory / name
            if not path.is_file():
                raise FileNotFoundError(f"缺少模型文件 {path}")
    return paths


class GpuMemoryError(RuntimeError):
    pass


def binding_copy(psd):
    """Reassemble the existing layer maps for PSD2Live's own left/right detection."""
    source = psd.with_suffix("")
    destination = source.parent / "binding" / source.name
    shutil.copytree(source, destination, ignore=shutil.ignore_patterns("optimized"), dirs_exist_ok=True)
    subprocess.run([
        str(python), "-X", "utf8", "-c",
        "import sys; from utils.inference_utils import further_extr; "
        "further_extr(sys.argv[1], rotate=False, save_to_psd=True, tblr_split=False)",
        str(destination.resolve()),
    ], env=dict(os.environ, HF_HUB_OFFLINE="1"), check=True)
    return destination.parent / psd.name


def split_image(image, job, resolution=768, steps=30, seed=42, tblr_split=False, progress=None):
    try:
        return _split_once(image, job, resolution, steps, seed, tblr_split, progress)
    except GpuMemoryError:
        if progress is None or resolution <= 768:
            raise
    # A new process releases the failed allocation. Keep partial layers out of the retry.
    progress(.01, f"{resolution} 显存不足，自动改用 768 重试一次")
    return _split_once(image, job / "retry-768", 768, steps, seed, tblr_split, progress)


def _split_once(image, job, resolution, steps, seed, tblr_split, progress):
    paths = model_paths()
    job.mkdir(exist_ok=True, parents=True)
    env = dict(os.environ, HF_HUB_OFFLINE="1", PYTHONUTF8="1")
    cmd = [
        str(python), "-u", str(repo / "inference/scripts/inference_psd.py"),
        "--srcp", str(image.resolve()), "--save_dir", str(job.resolve()),
        "--device", device, "--group_offload", "--save_to_psd",
        "--repo_id_layerdiff", str(paths["layerdiff3d"]),
        "--repo_id_depth", str(paths["marigold"]),
        "--resolution", str(resolution), "--resolution_depth", str(min(resolution, 768)),
        "--inference_steps", str(steps), "--seed", str(seed),
    ]
    if tblr_split:
        cmd.append("--tblr_split")
    if progress:
        stream_inference(cmd, env, progress, resolution)
    else:
        subprocess.run(cmd, cwd=repo, env=env, check=True)
    psd = job / (image.stem + ".psd")
    if not psd.is_file():
        raise FileNotFoundError(psd)
    return psd


def stream_inference(cmd, env, progress, resolution):
    stages = [("身体拆层", .05, .40), ("面部拆层", .40, .70), ("深度估计", .70, .88)]
    stage = 0
    previous = None
    tail = deque(maxlen=12)
    progress(.01, f"加载本地模型 · 拆层 {resolution} px · 深度 {min(resolution, 768)} px")
    with subprocess.Popen(cmd, cwd=repo, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, encoding="utf-8", errors="replace") as proc:
        for line in proc.stdout:
            line = line.strip()
            if not line:
                continue
            tail.append(line)
            if line.startswith("running marigold"):
                stage = 2
                progress(.70, "加载深度模型")
            elif line.startswith("LayerDiff peak"):
                progress(.69, line)
            elif line.startswith("Marigold peak"):
                progress(.89, "导出分层 PSD")
            match = re.match(r"\d+%\|.*?\|\s*(\d+)/(\d+)\s+\[", line)
            if match and stage < len(stages):
                step, total = map(int, match.groups())
                if total <= 1 or previous == (step, total):
                    continue
                previous = (step, total)
                label, start, end = stages[stage]
                progress(start + (end-start)*step/total, f"{label} · {step}/{total}")
                if step == total:
                    stage += 1
        if proc.wait():
            detail = "\n".join(tail)
            if any(marker in detail.lower() for marker in (
                "cuda out of memory", "cuda error: out of memory", "cuda_error_out_of_memory",
                "ur_result_error_out_of_device_memory", "xpu out of memory",
                "xpu error: out of memory", "xpu backend out of memory",
            )):
                raise GpuMemoryError(
                    f"显卡显存不足，无法完成 {resolution} px 拆层。请关闭其他占用显存的程序，或降低拆分分辨率后重试。"
                )
            raise RuntimeError(detail[-1200:])


if __name__ == "__main__":
    main()
