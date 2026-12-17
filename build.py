"""Package only the pinned See-through source and the workflow allowlist."""
from pathlib import Path
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED
from prepare import install, SOURCES

files = [
    "cuda.patch", "README.md",
    "prepare.py", "run_xpu.py", "psd_order.py", "spine_bind.py", "layer_editor.html",
    "eye_order.py", "eyes.patch", "intel-xpu.patch", "pipeline.patch", "ocs.patch",
]
with tempfile.TemporaryDirectory() as tmp:
    install(SOURCES[0], Path(tmp), sys.argv[1])
    for backend in ("CUDA", "XPU"):
        suffix = "-cuda" if backend == "CUDA" else ""
        scripts = [name + suffix + ".bat" for name in ("1-install", "2-download-models", "3-run")]
        output = Path(f"See-through-{backend}.zip")
        with ZipFile(output, "w", ZIP_DEFLATED) as bundle:
            for path in sorted(Path(tmp).rglob("*")):
                if path.is_file():
                    bundle.write(path, path.relative_to(tmp).as_posix())
            for name in files + scripts:
                bundle.write(name)
            bundle.write("BUILD.md", "START-HERE.md")
        with ZipFile(output) as bundle:
            assert bundle.testzip() is None
            assert b"--device" in bundle.read("see-through-main/inference/scripts/inference_psd.py")
            assert b"eye_order" in bundle.read("see-through-main/common/utils/inference_utils.py")
            assert b"spine_bind.adjusted" in bundle.read("pipeline.patch")
            assert b"function openBones(" in bundle.read("layer_editor.html")
            assert b"skeleton.Rig.from_dict" in bundle.read("spine_bind.py")
