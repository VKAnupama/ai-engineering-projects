import json
import os
import re
import urllib.request
import urllib.error

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")

TOOLS = [
    {"type": "function", "function": {
        "name": "get_cpu_info", "description": "Get CPU model, core and thread details.",
        "parameters": {"type": "object", "properties": {}, "required": []}}},
    {"type": "function", "function": {
        "name": "get_memory_info", "description": "Get RAM totals and usage.",
        "parameters": {"type": "object", "properties": {}, "required": []}}},
    {"type": "function", "function": {
        "name": "get_storage_info", "description": "Get disks, sizes, types and filesystem usage.",
        "parameters": {"type": "object", "properties": {}, "required": []}}},
    {"type": "function", "function": {
        "name": "get_gpu_info", "description": "Get detected graphics adapters.",
        "parameters": {"type": "object", "properties": {}, "required": []}}},
    {"type": "function", "function": {
        "name": "get_motherboard_info", "description": "Get motherboard or virtual-machine board information when available.",
        "parameters": {"type": "object", "properties": {}, "required": []}}}
]

TOOL_TO_KEY = {
    "get_cpu_info": "cpu",
    "get_memory_info": "memory",
    "get_storage_info": "storage",
    "get_gpu_info": "gpu",
    "get_motherboard_info": "motherboard",
}

SYSTEM_PROMPT = """You are a Linux hardware Q&A assistant.
Use the provided read-only hardware tools to answer questions about this machine.
Call only the relevant tool(s). Never guess hardware values. If information is missing,
say it is unavailable. Explain that a VirtualBox guest sees virtualized resources rather
than the host laptop's complete physical hardware. Never suggest running arbitrary shell
commands. For upgrade compatibility, do not claim a maximum RAM capacity or free slot
unless the collected data explicitly provides it. Keep answers clear and concise."""

def _post(payload):
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/chat", data=body,
        headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req, timeout=300) as response:
        return json.loads(response.read().decode("utf-8"))

def _fallback_tool(question):
    """Safe keyword fallback if Ollama is unavailable; maps only to fixed tools."""
    q = question.lower()
    if any(x in q for x in ("ram", "memory")):
        return "memory"
    if any(x in q for x in ("cpu", "processor", "core", "thread")):
        return "cpu"
    if any(x in q for x in ("ssd", "nvme", "disk", "storage", "drive")):
        return "storage"
    if any(x in q for x in ("gpu", "graphics", "video card")):
        return "gpu"
    if any(x in q for x in ("motherboard", "mainboard", "board")):
        return "motherboard"
    if any(x in q for x in ("hardware", "system specs", "system information", "computer")):
        return "all"
    return None

def _fallback_answer(question, tool_data):
    if tool_data is None:
        return ("I can inspect CPU, RAM, storage, GPU, and motherboard information. "
                "Please ask about one of these components.")
    if isinstance(tool_data, dict) and "all" in tool_data:
        return "Here is the hardware information available to this Kali Linux environment:\n" + json.dumps(tool_data["all"], indent=2)
    return "Here is the information collected from this system:\n" + json.dumps(tool_data, indent=2)

def answer_question(question, history, tool_runner):
    """Ollama tool-calling loop. Only the allow-listed registry is executable."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(history[-8:])
    messages.append({"role": "user", "content": question})
    try:
        first = _post({"model": OLLAMA_MODEL, "messages": messages, "tools": TOOLS, "stream": False})
        assistant_message = first.get("message", {})
        calls = assistant_message.get("tool_calls", [])
        if not calls:
            return {"answer": assistant_message.get("content", "I could not produce an answer."), "tool": None}

        messages.append(assistant_message)
        tool_names = []
        for call in calls[:5]:
            function = call.get("function", {})
            name = function.get("name", "")
            key = TOOL_TO_KEY.get(name)
            if not key:
                continue
            result = tool_runner(key)
            tool_names.append(key)
            messages.append({
                "role": "tool",
                "content": json.dumps(result, ensure_ascii=False),
                "name": name
            })
        final = _post({"model": OLLAMA_MODEL, "messages": messages, "stream": False})
        return {"answer": final.get("message", {}).get("content", "No answer returned."), "tool": ", ".join(tool_names)}
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError, ValueError) as exc:
        key = _fallback_tool(question)
        if key == "all":
            data = {name: tool_runner(name) for name in ("cpu", "memory", "storage", "gpu", "motherboard")}
            return {"answer": _fallback_answer(question, {"all": data}) + "\n\n(Ollama is unavailable; showing collected data without an AI-generated summary.)", "tool": "all"}
        data = tool_runner(key) if key else None
        note = "\n\n(Ollama is unavailable; this is a direct tool result.)"
        return {"answer": _fallback_answer(question, data) + note, "tool": key}
