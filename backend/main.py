"""
Main application file for the AI Assistant backend
"""
import sys
import os

# Add the parent directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uuid
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import our services
from backend.agents.ai_agent import ai_agent
from backend.models.chat_models import Message
from backend.utils.config import Config

# Initialize FastAPI app
app = FastAPI(title="Personal AI Assistant", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for request/response
class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    session_id: str
    user_id: str

class ChatResponse(BaseModel):
    response: str
    sources: Optional[List[str]] = None

# Health check endpoint
@app.get("/")
async def root():
    return {"message": "Personal AI Assistant is running!"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# Chat endpoint
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Handle chat interactions with the AI assistant
    """
    try:
        # Get the last user message
        user_message = request.messages[-1].content if request.messages else ""
        
        # Process with AI agent
        response = await ai_agent.process_message(
            user_message=user_message,
            conversation_id=request.session_id,
            user_id=request.user_id
        )
        
        return ChatResponse(response=response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Document upload endpoint
@app.post("/upload-document")
async def upload_document(
    file: UploadFile = File(...),
    session_id: str = Form(...),
    user_id: str = Form(...)
):
    """
    Handle document uploads (PDF, images, etc.)
    """
    try:
        # Read file content
        file_bytes = await file.read()
        
        # Get file extension
        file_extension = file.filename.split('.')[-1].lower() if '.' in file.filename else "unknown"
        
        # Process with AI agent
        response = await ai_agent.process_document(
            file_bytes=file_bytes,
            filename=file.filename,
            file_type=file_extension,
            conversation_id=session_id,
            user_id=user_id
        )
        
        return {"filename": file.filename, "status": "processed", "response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)