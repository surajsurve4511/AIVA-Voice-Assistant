# 🎙️ AIVA — Autonomous AI Voice Assistant & Local RAG System

> Privacy-first, offline-capable Windows voice assistant powered by local Ollama LLMs (`deepseek-coder-v2`), multi-format OCR document ingestion, and MongoDB vector knowledge retrieval.

---

## 📐 System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                 User Interaction & Audio I/O                │
│  ┌───────────────────────┐         ┌─────────────────────┐  │
│  │ Speech-to-Text        │         │ Text-to-Speech      │  │
│  │ (SpeechRecognition)   │         │ (pyttsx3 Audio)     │  │
│  └───────────┬───────────┘         └──────────▲──────────┘  │
└──────────────┼────────────────────────────────┼─────────────┘
               │                                │
               ▼                                │
┌───────────────────────────────────────────────┴─────────────┐
│                 AIVA Cognitive Core (Python)                │
│  ┌───────────────────────────────────────────────────────┐  │
│  │ Intent Classification & Command Dispatcher            │  │
│  │ Autonomous Script Generation & Sandbox Execution      │  │
│  └───────────────────────┬───────────────────────────────┘  │
│                          │                                  │
│                          ▼                                  │
│  ┌───────────────────────────────────────────────────────┐  │
│  │ Local Ollama LLM Bridge (`deepseek-coder-v2`)         │  │
│  └───────────────────────▲───────────────────────────────┘  │
└──────────────────────────┼──────────────────────────────────┘
                           │ Semantic Context
                           ▼
┌─────────────────────────────────────────────────────────────┐
│            Retrieval-Augmented Generation (RAG)             │
│  ┌─────────────────────────┐     ┌───────────────────────┐  │
│  │ Multi-Format Ingestion  │     │ MongoDB Knowledge     │  │
│  │ (PDF, DOCX, Tesseract)  │───► │ Store & Vector Cache  │  │
│  └─────────────────────────┘     └───────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## ✨ Key Features

- **Local LLM Intelligence**: Powered by Ollama running `deepseek-coder-v2` locally on CPU/GPU with zero external telemetry or cloud dependency.
- **Autonomous System Automation**: Synthesizes Python and shell scripts to automate Windows tasks, file operations, system diagnostics, and web searches.
- **Advanced RAG Knowledge Pipeline**: Ingests unstructured documents (PDF, Word, TXT) and scanned images via Tesseract OCR into a persistent MongoDB knowledge base.
- **Bi-directional Speech Interface**: Real-time microphone listening, wake-word activation, natural language understanding, and pyttsx3 voice response.
- **Containerized or Bare-Metal Deployment**: Run directly via Python virtual environment or deploy isolated services using Docker Compose.

---

## 💻 Tech Stack

| Category | Technology | Description |
|---|---|---|
| **Programming Language** | Python 3.8+ | Primary backend and automation scripting |
| **Local LLM Engine** | Ollama (`deepseek-coder-v2`) | Local inference engine for natural language & code |
| **Speech Processing** | SpeechRecognition & PyAudio | Microphone stream capture and acoustic processing |
| **Voice Synthesis** | pyttsx3 | Offline multi-voice speech synthesis |
| **OCR & Document Parsing** | Tesseract OCR & PyPDF2 / python-docx | Multimodal text extraction from documents and images |
| **Database** | MongoDB | Persistent document store, vector embeddings, and conversation state |
| **Containerization** | Docker & Docker Compose | Containerized service orchestration |

---

## 📋 Prerequisites & System Requirements

- **Operating System**: Windows 10/11 (or Linux with audio drivers)
- **Python**: v3.8 through v3.11
- **Ollama**: Installed from [ollama.ai](https://ollama.ai) with `deepseek-coder-v2` pulled:
  ```bash
  ollama pull deepseek-coder-v2
  ```
- **MongoDB**: Community Server running locally or via Docker
- **Tesseract OCR**: Installed and added to system PATH for image OCR capabilities

---

## 🚀 Installation & Quickstart

```bash
# 1. Navigate to the voice assistant folder
cd "/home/suraj/Suraj/MY_OS/AIVA/voice_assistant"

# 2. Set up Python virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Run automated setup script
python setup.py

# 4. Configure environment variables (.env)
cp .env.example .env
# Edit .env to adjust MongoDB connection and Ollama host if needed

# 5. Launch AIVA
python main.py

# Or launch GUI assistant:
python app_ui.py
```

---

## 📂 Directory Structure

```
AIVA/
├── RAG - Advanced code.txt         # Production RAG pipeline implementation reference
├── Voice generation/               # Voice synthesis models and training audio assets
├── create_project_structure.py     # Workspace provisioning utility
└── voice_assistant/                # Production assistant application
    ├── app_ui.py                   # Desktop graphic user interface
    ├── docker-compose.yml          # Container configuration for MongoDB and services
    ├── main.py                     # CLI entrypoint and orchestrator loop
    ├── requirements.txt            # Python dependencies
    ├── setup.py                    # Automated prerequisite inspector and setup script
    └── src/                        # Modular audio, LLM, RAG, and execution engines
```

---

## 👤 Author & Attribution

- **Author**: Suraj Prakash Surve
- **Project**: AIVA (Artificial Intelligence Voice Assistant)
- **License**: Open-Source under the [MIT License](LICENSE)
