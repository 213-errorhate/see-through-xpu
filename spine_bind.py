"""Bridge the local PSD pipeline to OCS's CPU rigging and Spine 3.8 exporter."""
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
OCS = Path(os.environ.get("OCS_ROOT", ROOT / ".tools/ocs"))


def layout(psd, output):
    import run_xpu
    folder = Path(output) / "bones"
    folder.mkdir(exist_ok=True)
    result = subprocess.run([str(run_xpu.python), "-B", "-X", "utf8", __file__, str(psd),
                             str(folder), "--layout"], capture_output=True, encoding="utf8", errors="replace")
    if result.returncode:
        raise ValueError((result.stderr.strip().splitlines() or ["无法生成骨骼"])[-1])
    return json.loads((folder / "initial.json").read_text(encoding="utf8"))


def adjusted(initial, positions):
    canvas = initial["canvas"]
    if not isinstance(positions, dict) or set(positions) != {b["name"] for b in initial["bones"]}:
        raise ValueError("关节列表不完整，请刷新重试")
    bones = []
    for b in initial["bones"]:
        pair = positions[b["name"]]
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError("关节坐标格式不正确")
        for value, limit in zip(pair, (canvas["width"], canvas["height"])):
            if type(value) not in (int, float) or not 0 <= value <= limit or not math.isfinite(value):
                raise ValueError("关节坐标必须在画布内")
        bones.append(dict(b, x=pair[0], y=pair[1], source="user" if pair != [b["x"], b["y"]] else b["source"]))
    return dict(canvas=canvas, bones=bones)


def bind(psd, output, on_progress, on_log, span, placement=None):
    import pipeline
    import run_xpu

    folder = Path(output) / (psd.stem + "-spine")
    if not (OCS / "ocs/spine_export.py").is_file():
        raise RuntimeError(f"找不到 OCS，请检查 OCS_ROOT 路径 {OCS}")
    with tempfile.TemporaryDirectory(dir=output) as work:
        if placement is not None:
            (Path(work) / "placement.json").write_text(json.dumps(placement), encoding="utf8")
        cmd = [str(run_xpu.python), "-B", "-X", "utf8", "-u", __file__, str(psd), work]
        with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              encoding="utf8", errors="replace") as proc:
            last = ""
            for line in proc.stdout:
                last = line.strip()
                on_log(last)
                if last.startswith("STEP "):
                    _, percent, message = last.split(" ", 2)
                    on_progress(dict(stage="rigging", message=message,
                                     progress=span[0] + (span[1]-span[0])*int(percent)/100))
            if proc.wait():
                raise RuntimeError("Spine 绑定失败：" + last)
        generated = Path(work) / "model"
        archive = Path(output) / (folder.name + ".zip")
        pipeline.package(str(generated), str(Path(work) / "model.zip"))
        (Path(work) / "preview.html").replace(Path(output) / "spine-preview.html")
        generated.rename(folder)
        (Path(work) / "model.zip").replace(archive)
    return dict(name=psd.stem, psd=str(psd), model_dir=str(folder), zip=str(archive),
                skeleton=str(folder / "skeleton.json"),
                files=[str(p) for p in folder.rglob("*") if p.is_file()])


def export(psd, work, layout_only=False):
    sys.path.insert(0, str(OCS))
    from ocs import atlas, limbs, player, psd_io, rig, skeleton, spine_export
    from ocs.config import OcsSettings
    from PIL import Image
    from psd_tools import PSDImage

    print("STEP 5 读取 PSD 和图层顺序")
    doc = PSDImage.open(psd)
    if any(layer.kind != "pixel" for layer in doc):
        raise ValueError("请先将分组和智能对象转换成独立像素图层")
    data = psd_io.read_decomposition(psd, load_depth=False)
    parts = [p for p in data.parts if doc[p.meta["psd_index"]].visible and p.rgba[..., 3].any()]
    if not parts:
        raise ValueError("未找到可见的像素图层")
    if len({p.name for p in parts}) != len(parts):
        raise ValueError("图层名称重复，请先给每个部件设置唯一名称")
    data.parts = parts
    settings = OcsSettings()
    print("STEP 20 推算骨骼和关节位置")
    saved = work / "placement.json"
    if saved.is_file():
        bones = skeleton.Rig.from_dict(json.loads(saved.read_text(encoding="utf8")))
        if bones.canvas != data.canvas:
            raise ValueError("骨骼与 PSD 画布尺寸不符")
    else:
        bones = skeleton.guess_rig(data, parts)
    if layout_only:
        preview = Image.new("RGBA", data.canvas)
        for part in sorted(parts, key=lambda item: item.meta["psd_index"]):
            preview.alpha_composite(Image.fromarray(part.rgba), dest=part.offset)
        preview.thumbnail((2048, 2048))
        preview.save(work / "character.png")
        initial = bones.to_dict()
        for entry in initial["bones"]:
            for key, limit in zip(("x", "y"), data.canvas):
                entry[key] = min(limit, max(0, entry[key]))
        (work / "initial.json").write_text(json.dumps(initial), encoding="utf8")
        return
    pieces, _ = limbs.partition(data, parts, bones, settings.rig)
    print("STEP 40 生成网格和骨骼权重")
    built = rig.build_rig(data, pieces, bones, settings.rig)
    # Preserve the edited stacking order, including the order of split eye layers.
    built.slots.sort(key=lambda slot: built.part_images[slot.name].meta.get("psd_index", -1))
    print("STEP 70 导出散图和纹理图集")
    folder = work / "model"
    images = folder / "images"
    images.mkdir(parents=True)
    for name, part in built.part_images.items():
        if not name or Path(name).name != name or ":" in name:
            raise ValueError("图层名含有非法路径字符")
        Image.fromarray(part.rgba).save(images / (name + ".png"))
    packed = atlas.pack(built.part_images, settings.atlas)
    png, atlas_file = packed.write(folder, "skeleton")
    print("STEP 85 写入 Spine 3.8 骨骼和待机动画")
    path = spine_export.export_skeleton(built, folder / "skeleton.json", target_version="3.8.75")
    model = json.loads(path.read_text(encoding="utf8"))
    errors = spine_export.validate(model)
    if errors:
        raise ValueError(" / ".join(errors[:3]))
    print(f"骨骼 {len(built.bones)} · 插槽 {len(built.slots)} · 动画 {list(model['animations'])}")
    print("STEP 95 生成网页预览")
    preview = spine_export.export_skeleton(built, work / "preview.json")
    player.VENDOR_DIR = ROOT / ".tools/spine-player"
    player.build_preview(preview, atlas_file, png, work / "preview.html", title="Spine 预览")
    # Legacy atlas readers expect the first region immediately after "repeat".
    atlas_file.write_text(atlas_file.read_text(encoding="utf8").replace("pma: true\n", ""), encoding="utf8")


if __name__ == "__main__":
    export(Path(sys.argv[1]), Path(sys.argv[2]), "--layout" in sys.argv[3:])
