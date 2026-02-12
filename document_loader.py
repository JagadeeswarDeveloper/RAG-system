"""
Module for loading and parsing documents (PDF, TXT, DOCX)
"""
import os
import fitz  # PyMuPDF
from pathlib import Path
from typing import List, Dict


class DocumentLoader:
    """Load and parse various document formats"""
    
    @staticmethod
    def load_pdf(file_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        try:
            doc = fitz.open(file_path)
            for page_num in range(len(doc)):
                page = doc[page_num]
                text += f"\n--- Page {page_num + 1} ---\n"
                text += page.get_text()
            doc.close()
        except Exception as e:
            print(f"Error loading PDF {file_path}: {e}")
        return text
    
    @staticmethod
    def load_text(file_path: str) -> str:
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Error loading TXT {file_path}: {e}")
            return ""
    
    @staticmethod
    def load_file(file_path: str) -> tuple[str, str]:
        """
        Load document based on file extension
        Returns: (content, file_type)
        """
        file_ext = Path(file_path).suffix.lower()
        content = ""
        file_type = "unknown"
        
        if file_ext == '.pdf':
            content = DocumentLoader.load_pdf(file_path)
            file_type = "pdf"
        elif file_ext in ['.txt', '.md']:
            content = DocumentLoader.load_text(file_path)
            file_type = "text"
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")
        
        return content, file_type
    
    @staticmethod
    def load_documents(directory: str) -> List[Dict]:
        """
        Load all supported documents from a directory
        Returns list of dicts with 'content', 'filename', and 'type'
        """
        documents = []
        supported_formats = ['.pdf', '.txt', '.md']
        
        if not os.path.exists(directory):
            return documents
        
        for filename in os.listdir(directory):
            if any(filename.endswith(fmt) for fmt in supported_formats):
                file_path = os.path.join(directory, filename)
                try:
                    content, file_type = DocumentLoader.load_file(file_path)
                    if content.strip():
                        documents.append({
                            'content': content,
                            'filename': filename,
                            'type': file_type
                        })
                except Exception as e:
                    print(f"Error loading {filename}: {e}")
        
        return documents
