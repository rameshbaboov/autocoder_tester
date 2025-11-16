import subprocess
from pathlib import Path

def load_text(path:Path)->str:
    return path.read_text(encoding="utf-8", errors="ignore")

def read_text_safely(path:Path)->str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""

def run_cmd(cmd, cwd=None, shell=False):
    if isinstance(cmd, str) and not shell:
        # if user passes a string but shell=False, switch to shell=True
        return subprocess.run(cmd, cwd=cwd, shell=True, check=True, capture_output=True)
    return subprocess.run(cmd, cwd=cwd, shell=shell, check=True, capture_output=True)
