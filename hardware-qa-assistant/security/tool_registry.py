from tools.cpu import get_cpu_info
from tools.memory import get_memory_info
from tools.storage import get_storage_info
from tools.gpu import get_gpu_info
from tools.motherboard import get_motherboard_info
from parser.normalizer import normalize_component

# Only these Python functions can be called by the assistant.
TOOL_REGISTRY = {
    "cpu": get_cpu_info,
    "memory": get_memory_info,
    "storage": get_storage_info,
    "gpu": get_gpu_info,
    "motherboard": get_motherboard_info,
}

def run_tool(name):
    function = TOOL_REGISTRY.get(name)
    if function is None:
        return {"error": "Unknown or disallowed tool."}
    try:
        return normalize_component(name, function())
    except Exception as exc:
        # Avoid exposing stack traces or internal paths to the web client.
        return {"error": f"Could not collect {name} information: {type(exc).__name__}"}
