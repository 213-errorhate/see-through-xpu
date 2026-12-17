"""Build a Windows source bundle from the pinned upstream archive."""
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

revision = b"fc4440db7c076518e313f378e28b1504e9886a95"
scripts = ["1-install.bat", "2-download-models.bat", "3-run.bat"]
with tempfile.TemporaryDirectory() as tmp, ZipFile(sys.argv[1]) as archive:
    if archive.comment != revision:
        raise ValueError("Unexpected upstream commit")
    archive.extractall(tmp)
    source, = Path(tmp).iterdir()
    patch = Path("intel-xpu.patch").resolve()
    subprocess.run(["git", "apply", "--whitespace=error", str(patch)], cwd=source, check=True)
    output = Path("See-through-XPU.zip")
    with ZipFile(output, "w", ZIP_DEFLATED) as bundle:
        for path in sorted(source.rglob("*")):
            if path.is_file():
                bundle.write(path, path.relative_to(source).as_posix())
        for name in scripts:
            data = Path(name).read_bytes().replace(b"\r\n", b"\n")
            bundle.writestr(name, data.replace(b"\n", b"\r\n"))
        bundle.write("README.md", "README-XPU.md")
        bundle.write("BUILD.md", "START-HERE.md")
    with ZipFile(output) as bundle:
        assert bundle.testzip() is None
        assert b"--device" in bundle.read("inference/scripts/inference_psd.py")
        assert b"_prepare_xpu" in bundle.read("common/utils/inference_utils.py")
