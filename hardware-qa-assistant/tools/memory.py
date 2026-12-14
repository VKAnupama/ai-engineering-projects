from tools.common import read_text

def get_memory_info():
    text = read_text("/proc/meminfo")
    if text is None:
        return {"error": "/proc/meminfo is unavailable."}
    values = {}
    for line in text.splitlines():
        if ":" in line:
            key, raw = line.split(":", 1)
            parts = raw.strip().split()
            if parts and parts[0].isdigit():
                values[key] = int(parts[0]) * 1024
    total = values.get("MemTotal")
    available = values.get("MemAvailable")
    free = values.get("MemFree")
    def gib(n):
        return round(n / (1024 ** 3), 2) if n is not None else None
    return {
        "total": f"{gib(total)} GiB" if total is not None else "Unavailable",
        "available": f"{gib(available)} GiB" if available is not None else "Unavailable",
        "free": f"{gib(free)} GiB" if free is not None else "Unavailable",
        "total_bytes": total,
        "available_bytes": available,
        "note": "This is memory visible to the running Linux environment."
    }
