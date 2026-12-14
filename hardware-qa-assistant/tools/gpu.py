from tools.common import run_command

def get_gpu_info():
    result = run_command(["lspci", "-mm"])
    if not result["ok"]:
        return {"error": result["error"], "summary": "GPU information unavailable"}
    lines = [line.strip() for line in result["stdout"].splitlines()
             if "VGA compatible controller" in line or "3D controller" in line or "Display controller" in line]
    return {"adapters": lines, "summary": "; ".join(lines) if lines else "No display controller detected"}
