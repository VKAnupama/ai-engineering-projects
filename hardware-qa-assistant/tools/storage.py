import json
from tools.common import run_command

def get_storage_info():
    result = run_command(["lsblk", "-J", "-b", "-o", "NAME,SIZE,TYPE,MODEL,TRAN,MOUNTPOINT"])
    if not result["ok"]:
        return {"error": result["error"], "summary": "Storage data unavailable"}
    try:
        devices = json.loads(result["stdout"]).get("blockdevices", [])
    except json.JSONDecodeError:
        return {"error": "Could not parse lsblk output.", "summary": "Storage data unavailable"}
    def flatten(items):
        out = []
        for item in items:
            out.append({
                "name": item.get("name"),
                "size_bytes": item.get("size"),
                "type": item.get("type"),
                "model": item.get("model"),
                "transport": item.get("tran"),
                "mountpoint": item.get("mountpoint"),
            })
            out.extend(flatten(item.get("children") or []))
        return out
    disks = flatten(devices)
    physical = [d for d in disks if d["type"] == "disk"]
    summary = ", ".join(
        f'{d["name"]}: {round((d["size_bytes"] or 0)/(1024**3), 1)} GiB'
        + (f' ({d["transport"]})' if d["transport"] else "")
        for d in physical
    ) or "No disk devices found"
    return {"devices": disks, "summary": summary}
