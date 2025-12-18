"""
Memory Service for managing conversation history and long-term memory using Firestore
"""
import firebase_admin
from firebase_admin import credentials, firestore
from typing import List, Dict, Any, Optional
from datetime import datetime
from ..models.chat_models import Message, Conversation
from ..utils.config import Config

class MemoryService:
    """Service for managing AI assistant memory and conversation history"""
    
    def __init__(self):
        """Initialize the memory service with Firestore"""
        try:
            # Initialize Firebase Admin SDK
            if Config.FIREBASE_CONFIG_PATH and not firebase_admin._apps:
                cred = credentials.Certificate(Config.FIREBASE_CONFIG_PATH)
                firebase_admin.initialize_app(cred)
            
            # Initialize Firestore client
            self.db = firestore.client()
        except Exception as e:
            print(f"Warning: Could not initialize Firestore: {str(e)}")
            self.db = None
    
    async def save_conversation(self, conversation: Conversation) -> bool:
        """
        Save conversation to Firestore
        
        Args:
            conversation: Conversation object to save
            
        Returns:
            Boolean indicating success
        """
        if not self.db:
            print("Firestore not initialized, skipping save")
            return False
            
        try:
            # Convert conversation to dictionary
            conv_dict = conversation.dict()
            
            # Save to Firestore
            doc_ref = self.db.collection('conversations').document(conversation.id)
            await doc_ref.set(conv_dict)
            return True
        except Exception as e:
            print(f"Error saving conversation: {str(e)}")
            return False
    
    async def get_conversation(self, conversation_id: str) -> Optional[Conversation]:
        """
        Retrieve conversation from Firestore
        
        Args:
            conversation_id: ID of the conversation to retrieve
            
        Returns:
            Conversation object or None if not found
        """
        if not self.db:
            return None
            
        try:
            doc_ref = self.db.collection('conversations').document(conversation_id)
            doc = await doc_ref.get()
            
            if doc.exists:
                data = doc.to_dict()
                # Convert timestamps
                if 'created_at' in data and isinstance(data['created_at'], datetime):
                    data['created_at'] = data['created_at'].isoformat()
                if 'updated_at' in data and isinstance(data['updated_at'], datetime):
                    data['updated_at'] = data['updated_at'].isoformat()
                
                # Convert messages
                messages = []
                for msg_data in data.get('messages', []):
                    if 'timestamp' in msg_data and isinstance(msg_data['timestamp'], datetime):
                        msg_data['timestamp'] = msg_data['timestamp'].isoformat()
                    messages.append(Message(**msg_data))
                
                data['messages'] = messages
                return Conversation(**data)
            return None
        except Exception as e:
            print(f"Error retrieving conversation: {str(e)}")
            return None
    
    async def add_message_to_conversation(self, conversation_id: str, message: Message) -> bool:
        """
        Add a message to an existing conversation
        
        Args:
            conversation_id: ID of the conversation
            message: Message to add
            
        Returns:
            Boolean indicating success
        """
        if not self.db:
            return False
            
        try:
            # Get existing conversation
            conversation = await self.get_conversation(conversation_id)
            
            if not conversation:
                # Create new conversation
                conversation = Conversation(
                    id=conversation_id,
                    user_id="temp_user",  # Will be replaced with actual user ID
                    messages=[message]
                )
            else:
                # Add message to existing conversation
                conversation.messages.append(message)
                conversation.updated_at = datetime.now()
            
            # Save updated conversation
            return await self.save_conversation(conversation)
        except Exception as e:
            print(f"Error adding message to conversation: {str(e)}")
            return False
    
    async def get_recent_messages(self, conversation_id: str, limit: int = 10) -> List[Message]:
        """
        Get recent messages from a conversation
        
        Args:
            conversation_id: ID of the conversation
            limit: Maximum number of messages to retrieve
            
        Returns:
            List of recent messages
        """
        conversation = await self.get_conversation(conversation_id)
        if conversation:
            # Return last N messages
            return conversation.messages[-limit:]
        return []

# Global instance
memory_service = MemoryService()