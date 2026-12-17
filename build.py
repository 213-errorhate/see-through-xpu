"""Package only the pinned See-through source and the workflow allowlist."""
from pathlib import Path
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED
from prepare import install, SOURCES

files = [
    "1-install.bat", "2-download-models.bat", "3-run.bat", "README.md",
    "prepare.py", "run_xpu.py", "psd_order.py", "spine_bind.py", "layer_editor.html",
    "eye_order.py", "eyes.patch", "intel-xpu.patch", "pipeline.patch", "ocs.patch",
]
with tempfile.TemporaryDirectory() as tmp:
    install(SOURCES[0], Path(tmp), sys.argv[1])
    output = Path("See-through-XPU.zip")
    with ZipFile(output, "w", ZIP_DEFLATED) as bundle:
        for path in sorted(Path(tmp).rglob("*")):
            if path.is_file():
                bundle.write(path, path.relative_to(tmp).as_posix())
        for name in files:
            bundle.write(name)
        bundle.write("BUILD.md", "START-HERE.md")
    with ZipFile(output) as bundle:
        assert bundle.testzip() is None
        assert b"--device" in bundle.read("see-through-main/inference/scripts/inference_psd.py")
        assert b"eye_order" in bundle.read("see-through-main/common/utils/inference_utils.py")
