# Voice Assistant with Ollama

This project creates a Windows voice assistant powered by Ollama's deepseek-coder-v2 model. The assistant can understand spoken commands, access system resources, generate scripts to fulfill requests, and execute them automatically.

## Features

- Voice recognition and text-to-speech capabilities
- Automatic learning from documents (PDF, Word, text files, images, etc.)
- RAG (Retrieval-Augmented Generation) for knowledge-based responses
- MongoDB integration for data persistence
- Script generation and execution
- File system access and management
- Real-time learning from new documents

## Prerequisites

- Python 3.8+
- [MongoDB](https://www.mongodb.com/try/download/community)
- [Ollama](https://ollama.ai/download)
- [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki)

## Setup

1. Clone this repository
2. Run the setup script:

```bash
python setup.py
```

The setup script will:
- Check for required tools
- Install Python dependencies
- Create necessary directories
- Pull the deepseek-coder-v2 model in Ollama
- Create a default .env configuration file

## Configuration

Configuration is stored in the `.env` file:

- MongoDB connection details
- Ollama settings
- Voice parameters
- Document processing options
- System access permissions

You can modify this file to customize the assistant's behavior.

## Usage

### Start the Voice Assistant

```bash
python main.py
```

Or use the provided batch script:

```bash
start_assistant.bat
```

### Process Documents

To process a directory of documents and add them to the knowledge base:

```bash
python main.py --process-dir path/to/documents
```

### Watch for New Documents

To continuously monitor the knowledge base directory for new files:

```bash
python main.py --watch
```

## Project Structure

```
voice_assistant/
├── main.py                  # Main application entry point
├── config.py                # Configuration settings
├── requirements.txt         # Python dependencies
├── knowledge_base/          # Folder for learning materials
├── database/                # Database connection and operations
├── voice/                   # Voice recognition and synthesis
├── llm/                     # LLM interface with Ollama
├── extractors/              # Document processing modules
└── utils/                   # Utility functions
```

## Integration with Ollama and deepseek-coder-v2

The system uses Ollama's REST API to communicate with the deepseek-coder-v2 model. The integration includes:

1. Creating a custom Modelfile with system instructions
2. Adding knowledge documents as model parameters
3. Training the model with domain-specific information
4. Generating context-aware responses based on user queries

The `ollama_integration.py` module handles this integration, allowing the assistant to leverage deepseek-coder-v2's code generation capabilities.

## Adding Learning Materials

Place any documents you want the assistant to learn from in the `knowledge_base` directory. Supported formats include:

- PDF files
- Word documents (.docx)
- Text files
- Programming source code
- Images (with text content)

The system will automatically process these documents, extract their content, and make the information available to the assistant.

## Security Considerations

- The assistant has permission to execute scripts on your system
- You can restrict access to sensitive directories in the `.env` file
- Review generated scripts before allowing execution for sensitive operations

## Troubleshooting

- Check the `assistant.log` file for detailed logs
- Ensure MongoDB is running before starting the assistant
- Verify that Ollama is running and the model is downloaded
- Check that all Python dependencies are installed correctly