import logging
from pathlib import Path
from typing import Optional

from flask import Flask, render_template, request, jsonify

from config import BASE_DIR
from database.mongodb import setup_mongodb
from utils.knowledge_manager import KnowledgeManager
from llm.ollama_client import OllamaClient
from utils.script_executor import ScriptExecutor
from extractors.document_processor import DocumentProcessor


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def create_app() -> Flask:
    app = Flask(__name__, template_folder=str(BASE_DIR / "templates"), static_folder=str(BASE_DIR / "static"))

    # Initialize core services once
    setup_mongodb()
    knowledge_manager = KnowledgeManager()
    knowledge_manager.initialize()
    ollama_client = OllamaClient()
    script_executor = ScriptExecutor()
    doc_processor = DocumentProcessor()

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/chat")
    def chat():
        try:
            data = request.get_json(force=True)
            user_input: str = (data.get("message") or "").strip()
            filter_file: Optional[str] = (data.get("file") or "").strip() or None
            cite: bool = bool(data.get("cite"))
            if not user_input:
                return jsonify({"error": "Empty message"}), 400

            if cite:
                response, sources = ollama_client.process_query(
                    user_input, knowledge_manager, hinted_filename=filter_file, return_sources=True
                )
            else:
                response = ollama_client.process_query(
                    user_input, knowledge_manager, hinted_filename=filter_file
                )
            script_path: Optional[Path] = script_executor.extract_and_save_script(response)
            script_output: Optional[str] = None
            if script_path:
                script_output = script_executor.execute_script(script_path)

            payload = {"reply": response, "script_output": script_output}
            if cite:
                payload["sources"] = sources
            return jsonify(payload)
        except Exception as e:
            logger.exception("/chat error")
            return jsonify({"error": str(e)}), 500

    @app.post("/upload")
    def upload():
        try:
            if "file" not in request.files:
                return jsonify({"error": "No file part"}), 400
            file = request.files["file"]
            if file.filename == "":
                return jsonify({"error": "No selected file"}), 400

            upload_dir = BASE_DIR / "knowledge_base"
            upload_dir.mkdir(exist_ok=True)
            dest = upload_dir / file.filename
            file.save(dest)

            result = doc_processor.process_file(dest, knowledge_manager)
            return jsonify({
                "message": "File processed",
                "file": file.filename,
                "content_length": len(result.get("content", "")) if isinstance(result, dict) else 0,
            })
        except Exception as e:
            logger.exception("/upload error")
            return jsonify({"error": str(e)}), 500

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"})

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000)


