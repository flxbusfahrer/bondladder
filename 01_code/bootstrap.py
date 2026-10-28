"""Creates or repairs this machine's virtual environment, then starts run.py in it.

Called by the launchers in 04_executables/ with the system Python. Standard
library only, because nothing else is installed yet at this point.
"""
import hashlib
import platform
import shutil
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IS_WINDOWS = sys.platform == "win32"
# Separate venv per OS; ".nosync" stops iCloud from syncing it.
VENV = ROOT / (".venv-win" if IS_WINDOWS else ".venv-mac.nosync")
VENV_PYTHON = VENV / ("Scripts/python.exe" if IS_WINDOWS else "bin/python")
REQUIREMENTS = ROOT / "requirements.txt"
VENDOR = ROOT / "vendor"
STAMP = VENV / ".zinstreppe-stamp"


def wanted_stamp():
    digest = hashlib.sha256(REQUIREMENTS.read_bytes()).hexdigest()
    return f"{digest} {platform.python_version()}"


def venv_ok():
    if not STAMP.exists() or STAMP.read_text().strip() != wanted_stamp():
        return False
    # A venv copied from another machine has dangling interpreter paths.
    try:
        return subprocess.run([VENV_PYTHON, "-c", "import django"], capture_output=True).returncode == 0
    except OSError:
        return False


def pip_install(*extra):
    cmd = [VENV_PYTHON, "-m", "pip", "install", "--disable-pip-version-check", "-q", *extra, "-r", REQUIREMENTS]
    return subprocess.run(cmd).returncode == 0


def rebuild_venv():
    print(f"Setting up Python environment in {VENV.name} (first start only)...")
    if VENV.exists():
        shutil.rmtree(VENV)  # generated folder, safe to recreate
    venv.create(VENV, with_pip=True)
    if not pip_install("--no-index", "--find-links", VENDOR):
        print("Offline install from vendor/ failed, trying the internet...")
        if not pip_install():
            sys.exit("Could not install the requirements. Check your internet connection and try again.")
    STAMP.write_text(wanted_stamp())


def main():
    if sys.version_info < (3, 12):
        sys.exit(f"Python 3.12 or newer is required, found {platform.python_version()}.")
    if sys.version_info >= (3, 15):
        print(f"Warning: Python {platform.python_version()} is newer than Django officially supports (3.12-3.14).")
    if not venv_ok():
        rebuild_venv()
    try:
        sys.exit(subprocess.call([VENV_PYTHON, ROOT / "01_code" / "run.py"]))
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    main()
