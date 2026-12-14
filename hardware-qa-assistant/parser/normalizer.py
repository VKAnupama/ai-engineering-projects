"""Small normalization helpers for turning raw values into predictable structures."""

def clean_text(value):
    if value is None:
        return None
    cleaned = " ".join(str(value).split())
    return cleaned or None

def bytes_to_gib(value):
    try:
        return round(int(value) / (1024 ** 3), 2)
    except (TypeError, ValueError):
        return None

def normalize_component(name, data):
    """Ensure every component result is a dictionary and clean string values."""
    if not isinstance(data, dict):
        return {"error": f"Invalid result for {name}."}
    return {key: clean_text(value) if isinstance(value, str) else value
            for key, value in data.items()}
