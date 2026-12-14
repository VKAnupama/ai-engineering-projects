import subprocess

ALLOWED_EXECUTABLES = {"lscpu", "lsblk", "lspci"}

def run_command(args):
    """Run only fixed, internally defined argument lists; never accept user commands."""
    if not isinstance(args, list) or not args or args[0] not in ALLOWED_EXECUTABLES:
        return {"ok": False, "error": "Command is not allow-listed."}
    try:
        completed = subprocess.run(
            args, capture_output=True, text=True, check=False, timeout=10
        )
        if completed.returncode != 0:
            return {"ok": False, "error": completed.stderr.strip() or f"Exit code {completed.returncode}"}
        return {"ok": True, "stdout": completed.stdout}
    except FileNotFoundError:
        return {"ok": False, "error": f"Required utility '{args[0]}' is not installed."}
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "Inspection command timed out."}

def read_text(path):
    """Read only known system information files; paths are hard-coded by callers."""
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as file:
            return file.read().strip()
    except (OSError, PermissionError):
        return None
