"""
Data models for the AI Assistant
"""
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class Message(BaseModel):
    """Represents a single message in a conversation"""
    role: str  # "user", "assistant", "system", "tool"
    content: str
    timestamp: datetime = None
    
    def __init__(self, **data):
        super().__init__(**data)
        if self.timestamp is None:
            self.timestamp = datetime.now()

class Conversation(BaseModel):
    """Represents a complete conversation"""
    id: str
    user_id: str
    messages: List[Message]
    created_at: datetime = None
    updated_at: datetime = None
    
    def __init__(self, **data):
        super().__init__(**data)
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()

class Document(BaseModel):
    """Represents an uploaded document"""
    id: str
    filename: str
    file_type: str  # "pdf", "image", "text"
    file_path: str
    user_id: str
    session_id: str
    uploaded_at: datetime = None
    processed: bool = False
    extracted_text: Optional[str] = None
    
    def __init__(self, **data):
        super().__init__(**data)
        if self.uploaded_at is None:
            self.uploaded_at = datetime.now()

class ToolCall(BaseModel):
    """Represents a tool call made by the AI"""
    id: str
    name: str
    arguments: Dict[str, Any]
    result: Optional[Any] = None
    executed_at: datetime = None
    
    def __init__(self, **data):
        super().__init__(**data)
        if self.executed_at is None:
            self.executed_at = datetime.now()