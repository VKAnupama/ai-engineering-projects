from tools.common import run_command

def get_cpu_info():
    result = run_command(["lscpu"])
    if not result["ok"]:
        return {"error": result["error"]}
    fields = {}
    for line in result["stdout"].splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return {
        "model": fields.get("Model name") or fields.get("Architecture", "Unavailable"),
        "architecture": fields.get("Architecture", "Unavailable"),
        "cores": fields.get("CPU(s)", "Unavailable"),
        "threads_per_core": fields.get("Thread(s) per core", "Unavailable"),
        "vendor": fields.get("Vendor ID", "Unavailable"),
        "virtualization": fields.get("Virtualization", "Unavailable"),
    }
