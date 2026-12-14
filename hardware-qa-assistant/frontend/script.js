const hardwareEl = document.getElementById("hardware");
const messagesEl = document.getElementById("messages");
const form = document.getElementById("chat-form");
const input = document.getElementById("question");
const sendButton = form.querySelector("button");

function addMessage(text, role) {
  const el = document.createElement("div");
  el.className = `message ${role}`;
  el.textContent = text;
  messagesEl.appendChild(el);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

async function loadHardware() {
  hardwareEl.innerHTML = "<p>Collecting hardware information…</p>";
  try {
    const response = await fetch("/api/hardware");
    if (!response.ok) throw new Error("Could not load hardware information.");
    const data = await response.json();
    const entries = [
      ["CPU", data.cpu?.model || data.cpu?.error || "Not available"],
      ["Memory", data.memory?.total || data.memory?.error || "Not available"],
      ["Storage", data.storage?.summary || data.storage?.error || "Not available"],
      ["GPU", data.gpu?.summary || data.gpu?.error || "Not available"],
      ["Motherboard", data.motherboard?.summary || data.motherboard?.error || "Not available"]
    ];
    hardwareEl.replaceChildren();
    for (const [label, value] of entries) {
      const card = document.createElement("article");
      card.className = "info-card";
      const name = document.createElement("span");
      name.textContent = label;
      const detail = document.createElement("strong");
      detail.textContent = value;
      card.append(name, detail);
      hardwareEl.appendChild(card);
    }
  } catch (error) {
    hardwareEl.textContent = error.message;
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message) return;
  addMessage(message, "user");
  input.value = "";
  sendButton.disabled = true;
  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({message})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Request failed.");
    addMessage(data.answer, "assistant");
  } catch (error) {
    addMessage(`Error: ${error.message}`, "assistant");
  } finally {
    sendButton.disabled = false;
    input.focus();
  }
});

document.getElementById("refresh").addEventListener("click", loadHardware);
loadHardware();
