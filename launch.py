"""Source beta launcher. Run with Python 3.12 -I -S on Windows x64."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
LOCK = ROOT / 'requirements-win.lock'


def prepare(approve):
    """Install only after consent. Publish a complete private package folder atomically."""
    digest = hashlib.sha256(LOCK.read_bytes()).hexdigest()[:16]
    target = ROOT / ('.dunn-libs-' + digest)
    if target.is_dir():
        return target, False
    if not approve():
        return None, False
    stage = Path(tempfile.mkdtemp(prefix='.dunn-install-', dir=ROOT))
    print('Setting up Dunn in this folder. This may take a minute.', flush=True)
    subprocess.run([
        sys.executable, '-I', '-m', 'pip', '--isolated', '--disable-pip-version-check',
        '--no-input', 'install', '--index-url', 'https://pypi.org/simple',
        '--require-hashes', '--only-binary=:all:', '--no-cache-dir',
        '--target', str(stage), '-r', str(LOCK),
    ], check=True, cwd=ROOT)
    try:
        stage.rename(target)
    except FileExistsError:
        if not target.is_dir():
            raise
    return target, True


def approve():
    from tkinter import messagebox
    return messagebox.askyesno('Set up Dunn File Renamer',
        'Download about 8.3 MB of Python libraries from PyPI into this folder?\n\n'
        'Dunn checks the downloads against the release hashes. No documents are opened during setup.',
        default='no')


def start():
    from tkinter import messagebox
    if os.name!='nt' or sys.version_info[:2]!=(3,12) or sys.maxsize<=2**32 or 'amd64' not in sys.version.lower():
        messagebox.showerror('Dunn File Renamer','This beta requires Windows and x64 Python 3.12 with Tk.')
        return 1
    try:
        packages, first = prepare(approve)
        if packages is None:
            return 0
        sys.path.extend([str(packages), str(ROOT)])
        from dunn.__main__ import main
    except (OSError, ImportError, subprocess.CalledProcessError):
        messagebox.showerror('Dunn setup stopped',
            'Check your connection, available space and permission to write to this folder. '
            'Try a fresh extraction in a short local path. If Windows blocked a file or a hash failed, '
            'stop and keep protections on. See START-HERE.txt.')
        return 1
    main(setup=first)
    return 0


if __name__=='__main__':
    sys.exit(start())
