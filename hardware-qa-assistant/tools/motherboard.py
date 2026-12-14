from tools.common import read_text, run_command

def get_motherboard_info():
    # DMI files are often readable without root; do not invoke sudo automatically.
    paths = {
        "manufacturer": "/sys/class/dmi/id/board_vendor",
        "product": "/sys/class/dmi/id/board_name",
        "version": "/sys/class/dmi/id/board_version",
        "bios_vendor": "/sys/class/dmi/id/bios_vendor",
    }
    data = {key: read_text(path) for key, path in paths.items()}
    data = {key: value.strip() for key, value in data.items() if value and value.strip()}
    if data:
        data["summary"] = " ".join([data.get("manufacturer", ""), data.get("product", "")]).strip() or "Board data detected"
        data["note"] = "In a virtual machine, this may describe the virtual motherboard."
        return data
    return {"summary": "Motherboard details unavailable (DMI data may require permissions or may not be exposed)."}
