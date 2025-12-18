"""
Configuration utilities for the AI Assistant
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    # Google Cloud Settings
    GOOGLE_CLOUD_PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT_ID", "your-project-id")
    GOOGLE_CLOUD_REGION = os.getenv("GOOGLE_CLOUD_REGION", "us-central1")
    
    # Vertex AI Settings
    VERTEX_AI_LOCATION = os.getenv("VERTEX_AI_LOCATION", "us-central1")
    GEMINI_MODEL_NAME = os.getenv("GEMINI_MODEL_NAME", "gemini-1.5-pro-001")
    
    # API Keys
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    SERPER_API_KEY = os.getenv("SERPER_API_KEY")
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
    
    # Storage Settings
    BUCKET_NAME = os.getenv("BUCKET_NAME", "ai-assistant-bucket")
    
    # Firebase Settings
    FIREBASE_CONFIG_PATH = os.getenv("FIREBASE_CONFIG_PATH")
    
    # Validate essential configuration
    @classmethod
    def validate(cls):
        """Validate that all required configuration is present"""
        required_vars = []
        
        missing_vars = [var for var in required_vars if not getattr(cls, var)]
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {missing_vars}")
            
        return True