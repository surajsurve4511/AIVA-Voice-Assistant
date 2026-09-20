import os
import re
import logging
import subprocess
from pathlib import Path
import tempfile
import uuid
import sys

from config import ENABLE_SCRIPT_EXECUTION, RESTRICTED_PATHS, TEMP_DIR

logger = logging.getLogger(__name__)

class ScriptExecutor:
    def __init__(self):
        """Initialize script executor"""
        self.allowed_exts = {
            'python': '.py',
            'powershell': '.ps1',
            'batch': '.bat',
            'cmd': '.bat',
            'shell': '.sh',
            'bash': '.sh',
            'javascript': '.js',
            'js': '.js',
        }
        
        # Create temp directory if it doesn't exist
        os.makedirs(TEMP_DIR, exist_ok=True)
        
        logger.info(f"Script executor initialized. Script execution enabled: {ENABLE_SCRIPT_EXECUTION}")
    
    def extract_and_save_script(self, text):
        """Extract code blocks from text and save to temporary file"""
        if not ENABLE_SCRIPT_EXECUTION:
            logger.info("Script execution is disabled")
            return None
            
        # Find code blocks with language tag
        pattern = r"```(\w+)\n(.*?)```"
        matches = re.findall(pattern, text, re.DOTALL)
        
        if not matches:
            return None
            
        # Use first code block that matches a supported language
        for lang, code in matches:
            lang = lang.lower()
            
            if lang in self.allowed_exts:
                # Create a unique file name
                file_ext = self.allowed_exts[lang]
                file_name = f"script_{uuid.uuid4().hex}{file_ext}"
                file_path = Path(TEMP_DIR) / file_name
                
                # Write code to file
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(code)
                
                logger.info(f"Saved {lang} script to {file_path}")
                return file_path
        
        return None
    
    def execute_script(self, script_path):
        """Execute the script at the given path"""
        if not ENABLE_SCRIPT_EXECUTION:
            logger.info("Script execution is disabled")
            return "Script execution is disabled"
            
        script_path = Path(script_path)
        
        if not script_path.exists():
            logger.error(f"Script file not found: {script_path}")
            return "Script file not found"
            
        # Check if script is in allowed location
        for restricted_path in RESTRICTED_PATHS:
            if restricted_path and str(script_path).startswith(restricted_path):
                logger.error(f"Script execution denied: {script_path} is in restricted path")
                return "Script execution denied due to restricted path"
        
        # Get file extension
        file_ext = script_path.suffix.lower()
        
        # Prepare execution command based on file extension
        try:
            if file_ext == '.py':
                cmd = [sys.executable, str(script_path)]
            elif file_ext == '.ps1':
                cmd = ['powershell', '-ExecutionPolicy', 'Bypass', '-File', str(script_path)]
            elif file_ext == '.bat':
                cmd = [str(script_path)]
            elif file_ext == '.sh':
                cmd = ['bash', str(script_path)]
            elif file_ext == '.js':
                cmd = ['node', str(script_path)]
            else:
                logger.error(f"Unsupported script type: {file_ext}")
                return f"Unsupported script type: {file_ext}"
            
            # Execute script
            logger.info(f"Executing script: {' '.join(cmd)}")
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30  # 30 second timeout
            )
            
            # Check result
            if result.returncode == 0:
                logger.info(f"Script executed successfully: {script_path}")
                return result.stdout
            else:
                logger.error(f"Script execution failed: {result.stderr}")
                return f"Script execution failed: {result.stderr}"
                
        except subprocess.TimeoutExpired:
            logger.error(f"Script execution timed out: {script_path}")
            return "Script execution timed out"
        except Exception as e:
            logger.error(f"Error executing script: {str(e)}")
            return f"Error executing script: {str(e)}"