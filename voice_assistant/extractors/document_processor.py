import datetime
import os
import logging
import tempfile
from pathlib import Path
from typing import Dict, Any, List, Optional

# PDF processing
import PyPDF2
from pdf2image import convert_from_path
import pytesseract
from PIL import Image

# Document processing
import docx

# Image processing
import cv2
import numpy as np

from config import KNOWLEDGE_BASE_DIR, OCR_LANG, TEMP_DIR
from database.mongodb import save_document_metadata

logger = logging.getLogger(__name__)

class DocumentProcessor:
    def __init__(self):
        """Initialize document processor"""
        # Ensure temp directory exists
        os.makedirs(TEMP_DIR, exist_ok=True)
        logger.info("Document processor initialized")
        
    def process_file(self, file_path: Path, knowledge_manager=None) -> Dict[str, Any]:
        """Process a file and extract its content"""
        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            return {"error": "File not found"}
            
        file_type = file_path.suffix.lower()
        
        try:
            if file_type in ['.pdf']:
                result = self.process_pdf(file_path)
            elif file_type in ['.docx', '.doc']:
                result = self.process_docx(file_path)
            elif file_type in ['.txt', '.md', '.py', '.js', '.html', '.css', '.cpp', '.c', '.h', '.java']:
                result = self.process_text_file(file_path)
            elif file_type in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif']:
                result = self.process_image(file_path)
            else:
                logger.warning(f"Unsupported file type: {file_type}")
                return {"error": f"Unsupported file type: {file_type}"}
                
            # Save metadata to database
            document_info = {
                "file_name": file_path.name,
                "file_path": str(file_path),
                "file_type": file_type,
                "size_bytes": os.path.getsize(file_path),
                "processed_timestamp": datetime.datetime.now(),
                "content_length": len(result.get("content", "")),
                "sections": len(result.get("sections", [])),
            }
            
            doc_id = save_document_metadata(document_info)
            result["document_id"] = str(doc_id) if doc_id else None
            
            # If knowledge manager is provided, add content to knowledge base
            if knowledge_manager:
                knowledge_manager.add_document(result)
                
            return result
            
        except Exception as e:
            logger.error(f"Error processing file {file_path}: {str(e)}")
            return {"error": str(e)}
    
    def process_directory(self, dir_path: Path, knowledge_manager=None) -> List[Dict[str, Any]]:
        """Process all files in a directory"""
        results = []
        
        if not dir_path.exists() or not dir_path.is_dir():
            logger.error(f"Directory not found: {dir_path}")
            return results
            
        for file_path in dir_path.glob("**/*"):
            if file_path.is_file():
                logger.info(f"Processing file: {file_path}")
                result = self.process_file(file_path, knowledge_manager)
                results.append(result)
                
        return results
    
    def process_pdf(self, file_path: Path) -> Dict[str, Any]:
        """Process a PDF file and extract text content"""
        content = ""
        sections = []
        images = []
        
        try:
            # Try to extract text directly
            with open(file_path, "rb") as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    
                    # If page has text content
                    if page_text and len(page_text.strip()) > 0:
                        content += page_text + "\n\n"
                        sections.append({
                            "page": page_num + 1,
                            "content": page_text
                        })
                    else:
                        # If no text content, try OCR
                        pdf_images = convert_from_path(file_path, first_page=page_num+1, last_page=page_num+1)
                        for img in pdf_images:
                            # Convert PIL Image to OpenCV format
                            img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
                            
                            # Preprocess image for better OCR
                            gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
                            gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
                            
                            # Save preprocessed image to temporary file
                            temp_file = Path(TEMP_DIR) / f"ocr_temp_{page_num}.png"
                            cv2.imwrite(str(temp_file), gray)
                            
                            # Perform OCR
                            ocr_text = pytesseract.image_to_string(Image.open(temp_file), lang=OCR_LANG)
                            
                            if ocr_text and len(ocr_text.strip()) > 0:
                                content += ocr_text + "\n\n"
                                sections.append({
                                    "page": page_num + 1,
                                    "content": ocr_text,
                                    "ocr": True
                                })
                                
                            # Clean up temp file
                            if temp_file.exists():
                                temp_file.unlink()
            
            return {
                "file_path": str(file_path),
                "content": content,
                "sections": sections,
                "images": images,
                "file_type": "pdf"
            }
            
        except Exception as e:
            logger.error(f"Error processing PDF {file_path}: {str(e)}")
            return {"error": str(e)}
    
    def process_docx(self, file_path: Path) -> Dict[str, Any]:
        """Process a Word document and extract text content"""
        content = ""
        sections = []
        
        try:
            doc = docx.Document(file_path)
            
            # Extract text from paragraphs
            for para in doc.paragraphs:
                if para.text.strip():
                    content += para.text + "\n\n"
                    sections.append({
                        "type": "paragraph",
                        "content": para.text
                    })
            
            # Extract text from tables
            for table in doc.tables:
                table_text = ""
                for row in table.rows:
                    row_text = " | ".join([cell.text for cell in row.cells])
                    table_text += row_text + "\n"
                
                if table_text.strip():
                    content += table_text + "\n\n"
                    sections.append({
                        "type": "table",
                        "content": table_text
                    })
            
            return {
                "file_path": str(file_path),
                "content": content,
                "sections": sections,
                "file_type": "docx"
            }
            
        except Exception as e:
            logger.error(f"Error processing DOCX {file_path}: {str(e)}")
            return {"error": str(e)}
    
    def process_text_file(self, file_path: Path) -> Dict[str, Any]:
        """Process a text file and extract content"""
        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as file:
                content = file.read()
                
            return {
                "file_path": str(file_path),
                "content": content,
                "sections": [{"type": "text", "content": content}],
                "file_type": file_path.suffix.lower()[1:]  # Remove dot from extension
            }
            
        except Exception as e:
            logger.error(f"Error processing text file {file_path}: {str(e)}")
            return {"error": str(e)}
    
    def process_image(self, file_path: Path) -> Dict[str, Any]:
        """Process an image file with OCR to extract text content"""
        try:
            # Read image with OpenCV
            img = cv2.imread(str(file_path))
            
            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Apply thresholding to preprocess the image
            gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
            
            # Save preprocessed image to temporary file
            temp_file = Path(TEMP_DIR) / f"ocr_temp_img.png"
            cv2.imwrite(str(temp_file), gray)
            
            # Perform OCR
            text = pytesseract.image_to_string(Image.open(temp_file), lang=OCR_LANG)
            
            # Clean up
            if temp_file.exists():
                temp_file.unlink()
                
            return {
                "file_path": str(file_path),
                "content": text,
                "sections": [{"type": "image_text", "content": text}],
                "file_type": "image",
                "ocr": True
            }
            
        except Exception as e:
            logger.error(f"Error processing image {file_path}: {str(e)}")
            return {"error": str(e)}