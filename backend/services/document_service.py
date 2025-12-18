"""
Document Processing Service for handling PDFs, images, and other file types
"""
import pdfplumber
from PIL import Image
import io
import os
from typing import Optional
from google.cloud import storage
from ..utils.config import Config
from ..models.chat_models import Document

class DocumentService:
    """Service for processing and managing documents"""
    
    def __init__(self):
        """Initialize the document service"""
        try:
            self.bucket_name = Config.BUCKET_NAME
            self.storage_client = storage.Client() if Config.FIREBASE_CONFIG_PATH else None
        except Exception as e:
            print(f"Warning: Could not initialize document service: {str(e)}")
            self.bucket_name = None
            self.storage_client = None
        
    def process_pdf(self, file_bytes: bytes) -> str:
        """
        Extract text from PDF file
        
        Args:
            file_bytes: PDF file bytes
            
        Returns:
            Extracted text
        """
        try:
            text = ""
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() or ""
            return text.strip()
        except Exception as e:
            raise Exception(f"Error processing PDF: {str(e)}")
    
    def process_image(self, file_bytes: bytes) -> str:
        """
        Process image file (placeholder for actual image processing)
        
        Args:
            file_bytes: Image file bytes
            
        Returns:
            Image description or metadata
        """
        try:
            image = Image.open(io.BytesIO(file_bytes))
            return f"Image processed: {image.format}, Size: {image.size}, Mode: {image.mode}"
        except Exception as e:
            raise Exception(f"Error processing image: {str(e)}")
    
    def upload_to_storage(self, file_bytes: bytes, filename: str, content_type: str) -> str:
        """
        Upload file to Google Cloud Storage
        
        Args:
            file_bytes: File content as bytes
            filename: Name of the file
            content_type: MIME type of the file
            
        Returns:
            Public URL of the uploaded file
        """
        if not self.storage_client:
            return f"File would be uploaded to: {filename} (storage not configured)"
            
        try:
            bucket = self.storage_client.bucket(self.bucket_name)
            blob = bucket.blob(filename)
            blob.upload_from_string(file_bytes, content_type=content_type)
            return f"gs://{self.bucket_name}/{filename}"
        except Exception as e:
            raise Exception(f"Error uploading to storage: {str(e)}")
    
    def process_document(self, file_bytes: bytes, filename: str, file_type: str) -> Document:
        """
        Process uploaded document based on its type
        
        Args:
            file_bytes: File content as bytes
            filename: Name of the file
            file_type: Type of the file (pdf, image, etc.)
            
        Returns:
            Document object with extracted information
        """
        try:
            # Process based on file type
            extracted_text = ""
            if file_type.lower() == "pdf":
                extracted_text = self.process_pdf(file_bytes)
            elif file_type.lower() in ["jpg", "jpeg", "png", "gif"]:
                extracted_text = self.process_image(file_bytes)
            else:
                # For text files or other types
                try:
                    extracted_text = file_bytes.decode('utf-8')
                except UnicodeDecodeError:
                    extracted_text = "Binary file processed"
            
            # Upload to storage
            content_type = self._get_content_type(file_type)
            file_path = self.upload_to_storage(file_bytes, filename, content_type)
            
            # Create document object
            import time
            document = Document(
                id=f"doc_{int(time.time())}",
                filename=filename,
                file_type=file_type,
                file_path=file_path,
                user_id="temp_user",  # Will be replaced with actual user ID
                session_id="temp_session",  # Will be replaced with actual session ID
                extracted_text=extracted_text,
                processed=True
            )
            
            return document
        except Exception as e:
            raise Exception(f"Error processing document: {str(e)}")
    
    def _get_content_type(self, file_type: str) -> str:
        """Get MIME content type based on file extension"""
        content_types = {
            "pdf": "application/pdf",
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "png": "image/png",
            "gif": "image/gif",
            "txt": "text/plain"
        }
        return content_types.get(file_type.lower(), "application/octet-stream")

# Global instance
document_service = DocumentService()