import os

# Define the project structure
project_name = "voice_assistant"
structure = [
    "knowledge_base",
    "database",
    "voice",
    "llm",
    "extractors",
    "utils",
]

# Create the main project directory
os.makedirs(project_name, exist_ok=True)

# Create subdirectories
for folder in structure:
    os.makedirs(os.path.join(project_name, folder), exist_ok=True)

# Create essential files
files = [
    "main.py",
    "config.py",
    "requirements.txt"
]

for file in files:
    open(os.path.join(project_name, file), 'w').close()

print(f"Project '{project_name}' structure created successfully.")


# Project Structure
# voice_assistant/
# ├── main.py                  # Main application entry point
# ├── config.py                # Configuration settings
# ├── requirements.txt         # Python dependencies
# ├── knowledge_base/          # Folder for learning materials
# ├── database/                # Database connection and operations
# ├── voice/                   # Voice recognition and synthesis
# ├── llm/                     # LLM interface with Ollama
# ├── extractors/              # Document processing modules
# └── utils/                   # Utility functions
