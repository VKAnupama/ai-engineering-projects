# Hardware Q&A Assistant

A local web-based assistant that answers questions using read-only information collected from the Linux system where the server runs.

## Important: VirtualBox

If you run this project inside Kali Linux in VirtualBox, it reports resources visible to the Kali virtual machine: allocated RAM, virtual CPU resources, virtual disks and the virtual graphics adapter. It does **not** automatically inspect the host laptop's full physical hardware.

## 1. Install System Utilities (Kali Linux)

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip pciutils util-linux
```

`lscpu`, `lsblk`, and `/proc/meminfo` are normally available on Linux. `lspci` is provided by `pciutils`.

## 2. Create and Activate a Virtual Environment

From the project directory, run:

```bash
cd hardware-qa-assistant
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 3. Install Ollama (Optional)

We use Ollama to run the AI model locally.

### Step 1: Install Ollama

Visit the official website:

[Ollama Official Download Page](https://ollama.com/download)

For Kali Linux, follow the Linux installation instructions.

### Step 2: Check Ollama Version

```bash
ollama --version
```

### Step 3: Download the AI Model

We use the `qwen2.5:3b` model.

```bash
ollama pull qwen2.5:3b
```

Wait for the download to finish. It may take some time.

**Note:** This model requires additional disk space and memory. Check your available VM storage and RAM before downloading.

### Step 4: Test the Model

```bash
ollama run qwen2.5:3b
```

Ask a test question:

```text
What is the difference between RAM and storage?
```

Exit using:

```text
/bye
```

### Step 5: Verify Ollama API

```bash
curl http://127.0.0.1:11434/api/tags
```

It should return JSON containing the installed models.

**Note:** Ollama generally runs as a system service after installation, so you usually do not need to run `ollama serve` manually.

Check its status:

```bash
systemctl status ollama
```

If the service is not running, start it:

```bash
sudo systemctl start ollama
```

If your machine cannot comfortably run this model, choose a smaller compatible tool-calling model and set `OLLAMA_MODEL` accordingly.

The application still has a keyword-based fallback if Ollama is unavailable, but the fallback returns raw collected data rather than an LLM summary.

## 4. How to Run the Project

### Step 1: Open the terminal and navigate to the project directory

For example, if you extracted the project into Downloads:

```bash
cd ~/Downloads/hardware-qa-assistant
```

Adjust the path if your project is stored elsewhere.

### Step 2: Activate the virtual environment

```bash
source venv/bin/activate
```

### Step 3: Check Ollama (if using the LLM)

```bash
systemctl status ollama
```

If it is not running:

```bash
sudo systemctl start ollama
```

### Step 4: Start the FastAPI application

Run this command from the project directory with the virtual environment activated:

```bash
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

Keep this terminal open while using the application.

### Step 5: Open the application

Open your Kali Linux browser and visit:

```text
http://127.0.0.1:8000
```

### Step 6: Start asking questions!

You can now ask questions about your Linux system's hardware through the chat interface.

## 5. Example Questions

- How much RAM does this system have?
- Which CPU is detected?
- What graphics adapter is available?
- Is the disk reported as NVMe?
- What motherboard information is available?

## 6. Safety and Limitations

- The project has only five predefined hardware checking functions.

- It uses safe commands to collect hardware information.

- User questions are not directly executed as Linux commands.

- The application does not need administrator (root) permission.

- When running in VirtualBox, it shows virtual machine hardware information, not the complete physical laptop hardware.

- Some motherboard and hardware upgrade details may not be available.

- Chat history is cleared when the application is restarted.
