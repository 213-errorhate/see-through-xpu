"""Install pinned sources without replacing an existing user checkout."""
from pathlib import Path
import shutil
import subprocess
import tempfile
from urllib.request import urlretrieve
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
SOURCES = [
    ("shitagaki-lab/see-through", "fc4440db7c076518e313f378e28b1504e9886a95", "see-through-main", ["intel-xpu", "eyes"]),
    ("Sheeber-2024/live2d-pipeline", "df6583ccd71dce6973e1c6212319b71039eea7ae", ".tools/pipeline", ["pipeline"]),
    ("sleeeppy/OCS", "141ae6280bc96351258c471837d5bf0fc519687f", ".tools/ocs", ["ocs"]),
]


def install(spec, base=ROOT, archive=None):
    repo, commit, name, patches = spec
    target = base / name
    marker = ".xpu-1.1.0"
    if target.exists():
        if (target / marker).is_file():
            return
        raise FileExistsError(f"Use a fresh folder or back up and move {target} first.")
    target.parent.mkdir(parents=True, exist_ok=True)
    print("Preparing", repo, flush=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        if archive is None:
            archive = Path(tmp) / "source.zip"
            urlretrieve(f"https://codeload.github.com/{repo}/zip/{commit}", archive)
        with ZipFile(archive) as z:
            if z.comment != commit.encode():
                raise ValueError("Unexpected revision of " + repo)
            z.extractall(Path(tmp) / "src")
        source, = (Path(tmp) / "src").iterdir()
        for patch in patches:
            subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "--no-index",
                            str(ROOT / (patch + ".patch"))], cwd=source, check=True)
        if "eyes" in patches:
            shutil.copyfile(ROOT / "eye_order.py", source / "common/utils/eye_order.py")
        (source / marker).write_text(commit)
        source.rename(target)


if __name__ == "__main__":
    for spec in SOURCES:
        install(spec)
