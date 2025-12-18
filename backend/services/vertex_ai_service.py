"""
Vertex AI Service for integrating with Google's Gemini models
"""
import vertexai
from vertexai.generative_models import GenerativeModel, Part
from vertexai.language_models import TextEmbeddingModel
from google.cloud import aiplatform
from typing import List, Dict, Any, Optional
import asyncio
from ..utils.config import Config

class VertexAIService:
    """Service for interacting with Vertex AI models"""
    
    def __init__(self):
        """Initialize the Vertex AI service"""
        try:
            # Initialize Vertex AI
            vertexai.init(
                project=Config.GOOGLE_CLOUD_PROJECT_ID,
                location=Config.VERTEX_AI_LOCATION
            )
            
            # Initialize models
            self.gemini_model = GenerativeModel(Config.GEMINI_MODEL_NAME)
            self.embedding_model = TextEmbeddingModel.from_pretrained("textembedding-gecko@003")
        except Exception as e:
            print(f"Warning: Could not initialize Vertex AI service: {str(e)}")
            self.gemini_model = None
            self.embedding_model = None
    
    async def generate_text(self, prompt: str, context: List[Dict[str, Any]] = None) -> str:
        """
        Generate text using the Gemini model
        
        Args:
            prompt: The prompt to send to the model
            context: Previous conversation context
            
        Returns:
            Generated text response
        """
        if not self.gemini_model:
            return "I'm sorry, but I'm not connected to the AI service right now. Please check your Google Cloud configuration."
            
        try:
            # Prepare the conversation history
            history = []
            if context:
                for msg in context:
                    history.append({
                        "role": msg["role"],
                        "parts": [msg["content"]]
                    })
            
            # Generate response
            response = await self.gemini_model.generate_content_async(
                contents=[prompt],
                generation_config={
                    "temperature": 0.7,
                    "top_p": 0.95,
                    "max_output_tokens": 8192,
                }
            )
            
            return response.text
        except Exception as e:
            return f"Sorry, I encountered an error: {str(e)}"
    
    async def generate_with_tools(self, prompt: str, tools: List[Dict]) -> Dict[str, Any]:
        """
        Generate response with tool calling capability
        
        Args:
            prompt: The prompt to send to the model
            tools: List of available tools
            
        Returns:
            Response with potential tool calls
        """
        if not self.gemini_model:
            return {
                "content": "I'm sorry, but I'm not connected to the AI service right now. Please check your Google Cloud configuration.",
                "tool_calls": []
            }
            
        try:
            # Configure tool usage
            response = await self.gemini_model.generate_content_async(
                contents=[prompt],
                tools=tools,
                generation_config={
                    "temperature": 0.7,
                    "top_p": 0.95,
                    "max_output_tokens": 8192,
                }
            )
            
            return {
                "content": response.text,
                "tool_calls": response.candidates[0].function_calls if response.candidates[0].function_calls else []
            }
        except Exception as e:
            return {
                "content": f"Sorry, I encountered an error: {str(e)}",
                "tool_calls": []
            }
    
    async def embed_text(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for texts
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embedding vectors
        """
        if not self.embedding_model:
            raise Exception("Embedding model not initialized")
            
        try:
            embeddings = await self.embedding_model.get_embeddings_async(texts)
            return [embedding.values for embedding in embeddings]
        except Exception as e:
            raise Exception(f"Error generating embeddings: {str(e)}")
    
    async def analyze_image(self, image_data: bytes, prompt: str = "Analyze this image") -> str:
        """
        Analyze an image using Gemini's vision capabilities
        
        Args:
            image_data: Image bytes
            prompt: Prompt for image analysis
            
        Returns:
            Analysis result
        """
        if not self.gemini_model:
            return "I'm sorry, but I'm not connected to the AI service right now. Please check your Google Cloud configuration."
            
        try:
            # Create image part
            image_part = Part.from_data(
                mime_type="image/jpeg",
                data=image_data
            )
            
            # Generate response
            response = await self.gemini_model.generate_content_async(
                contents=[image_part, prompt],
                generation_config={
                    "temperature": 0.4,
                    "top_p": 0.95,
                    "max_output_tokens": 2048,
                }
            )
            
            return response.text
        except Exception as e:
            return f"Sorry, I encountered an error analyzing the image: {str(e)}"

# Global instance
vertex_ai_service = VertexAIService()