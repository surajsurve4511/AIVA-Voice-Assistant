import os
import logging
import json
import httpx
from pathlib import Path

logger = logging.getLogger(__name__)

class OllamaIntegration:
    def __init__(self, base_url="http://localhost:11434", model="deepseek-coder-v2"):
        """Initialize Ollama integration"""
        self.base_url = base_url
        self.model = model
        logger.info(f"Initializing Ollama integration with model: {model}")
    
    def check_model_exists(self):
        """Check if the model exists in Ollama"""
        try:
            url = f"{self.base_url}/api/tags"
            with httpx.Client(timeout=10.0) as client:
                response = client.get(url)
                response.raise_for_status()
                models = response.json().get("models", [])
                
                return any(model["name"] == self.model for model in models)
        except Exception as e:
            logger.error(f"Error checking model existence: {str(e)}")
            return False
    
    def pull_model(self):
        """Pull the model"""
        try:
            url = f"{self.base_url}/api/pull"
            payload = {"name": self.model}
            
            with httpx.Client(timeout=120.0) as client:
                response = client.post(url, json=payload)
                response.raise_for_status()
                return True
        except Exception as e:
            logger.error(f"Error pulling model: {str(e)}")
            return False
    
    def create_custom_model(self, base_model="deepseek-coder-v2", modelfile_path=None, modelfile_content=None):
        """Create a custom model using a Modelfile"""
        try:
            if not modelfile_path and not modelfile_content:
                logger.error("Either modelfile_path or modelfile_content must be provided")
                return False
            
            # If path is provided, read from file
            if modelfile_path:
                with open(modelfile_path, 'r') as f:
                    modelfile_content = f.read()
            
            url = f"{self.base_url}/api/create"
            payload = {
                "name": f"{base_model}-custom",
                "modelfile": modelfile_content
            }
            
            with httpx.Client(timeout=300.0) as client:
                response = client.post(url, json=payload)
                response.raise_for_status()
                logger.info(f"Custom model created: {base_model}-custom")
                return True
        except Exception as e:
            logger.error(f"Error creating custom model: {str(e)}")
            return False
    
    def generate_modelfile(self, system_prompt, knowledge_files=None, output_path=None):
        """Generate a Modelfile with a system prompt and knowledge files"""
        try:
            modelfile = f"FROM {self.model}\n\n"
            
            # Add system instructions
            if system_prompt:
                modelfile += f"SYSTEM '''\n{system_prompt}\n'''\n\n"
            
            # Add knowledge files if any
            if knowledge_files and isinstance(knowledge_files, list):
                for file_path in knowledge_files:
                    if os.path.exists(file_path):
                        file_name = os.path.basename(file_path)
                        modelfile += f"# Including knowledge from {file_name}\n"
                        
                        with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                            content = f.read()
                            
                        modelfile += f"PARAMETER knowledge '''\n{content}\n'''\n\n"
            
            # Save to file if path provided
            if output_path:
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(modelfile)
                logger.info(f"Modelfile saved to {output_path}")
            
            return modelfile
        except Exception as e:
            logger.error(f"Error generating Modelfile: {str(e)}")
            return None
    
    def create_voice_assistant_model(self, knowledge_base_dir):
        """Create a voice assistant model with knowledge from files"""
        system_prompt = """
You are a voice-activated Windows assistant capable of understanding user requests,
generating appropriate scripts, and executing them. You have access to the user's
computer including files, applications, and system resources.

When responding to requests:
1. Analyze the request carefully
2. If the request requires a script to be executed, generate the appropriate code
3. Wrap the code in triple backticks with the language type (```python, ```powershell, etc.)
4. Keep your responses concise and focused on the task

You can use Python, PowerShell, Batch, or JavaScript to fulfill requests.
"""
        
        # Find knowledge files
        knowledge_files = []
        for root, dirs, files in os.walk(knowledge_base_dir):
            for file in files:
                file_path = os.path.join(root, file)
                file_ext = os.path.splitext(file)[1].lower()
                
                # Only include text-based files
                if file_ext in ['.txt', '.md', '.py', '.js', '.html', '.css', '.json']:
                    knowledge_files.append(file_path)
        
        modelfile_path = Path(knowledge_base_dir) / "voice_assistant.modelfile"
        
        # Generate Modelfile
        self.generate_modelfile(
            system_prompt=system_prompt,
            knowledge_files=knowledge_files,
            output_path=modelfile_path
        )
        
        # Create the custom model
        return self.create_custom_model(
            base_model=self.model,
            modelfile_path=modelfile_path
        )