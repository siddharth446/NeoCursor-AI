"""
Main AI Agent that orchestrates all services and tools
"""
from typing import List, Dict, Any, Optional
from ..services.vertex_ai_service import vertex_ai_service
from ..services.web_search_service import web_search_service
from ..services.document_service import document_service
from ..services.memory_service import memory_service
from ..services.code_execution_service import code_execution_service
from ..services.image_generation_service import image_generation_service
from ..models.chat_models import Message, Conversation
import json
import uuid
from datetime import datetime

class AIAgent:
    """Main AI Agent that handles all interactions"""
    
    def __init__(self):
        """Initialize the AI agent"""
        self.name = "Grok-4 Level AI Assistant"
        self.personality_traits = [
            "witty",
            "helpful",
            "truthful",
            "knowledgeable",
            "concise but thorough"
        ]
        self.supported_languages = ["English", "Hindi", "Hinglish"]
        
    async def process_message(self, user_message: str, conversation_id: str, user_id: str) -> str:
        """
        Process a user message and generate a response
        
        Args:
            user_message: The user's message
            conversation_id: ID of the conversation
            user_id: ID of the user
            
        Returns:
            AI-generated response
        """
        try:
            # Add user message to conversation history
            user_msg = Message(role="user", content=user_message, timestamp=datetime.now())
            await memory_service.add_message_to_conversation(conversation_id, user_msg)
            
            # Get recent conversation history
            recent_messages = await memory_service.get_recent_messages(conversation_id, limit=6)
            
            # Prepare context for the AI model
            context = []
            for msg in recent_messages:
                context.append({
                    "role": msg.role,
                    "content": msg.content
                })
            
            # Define available tools
            tools = self._get_available_tools()
            
            # Generate response with tool calling
            response_data = await vertex_ai_service.generate_with_tools(
                prompt=user_message,
                tools=tools
            )
            
            # Process any tool calls
            if response_data.get("tool_calls"):
                tool_results = await self._execute_tool_calls(response_data["tool_calls"])
                # Add tool results to context and regenerate response
                for result in tool_results:
                    context.append({
                        "role": "tool",
                        "content": json.dumps(result)
                    })
                
                # Regenerate response with tool results
                final_response = await vertex_ai_service.generate_text(
                    prompt=f"Based on the tool results, answer the user's question: {user_message}",
                    context=context
                )
            else:
                final_response = response_data["content"]
            
            # Add AI response to conversation history
            ai_msg = Message(role="assistant", content=final_response, timestamp=datetime.now())
            await memory_service.add_message_to_conversation(conversation_id, ai_msg)
            
            return final_response
        except Exception as e:
            error_msg = f"Sorry, I encountered an error: {str(e)}"
            # Log error and add to conversation
            error_message = Message(role="assistant", content=error_msg, timestamp=datetime.now())
            await memory_service.add_message_to_conversation(conversation_id, error_message)
            return error_msg
    
    def _get_available_tools(self) -> List[Dict[str, Any]]:
        """Define available tools for the AI agent"""
        return [
            {
                "name": "web_search",
                "description": "Search the web for current information",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Search query"
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "analyze_image",
                "description": "Analyze an image and extract information",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "image_description": {
                            "type": "string",
                            "description": "Description of the image to analyze"
                        }
                    },
                    "required": ["image_description"]
                }
            },
            {
                "name": "solve_math",
                "description": "Solve mathematical problems",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "problem": {
                            "type": "string",
                            "description": "Mathematical problem to solve"
                        }
                    },
                    "required": ["problem"]
                }
            },
            {
                "name": "execute_code",
                "description": "Safely execute Python code",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "code": {
                            "type": "string",
                            "description": "Python code to execute"
                        },
                        "language": {
                            "type": "string",
                            "description": "Programming language (default: python)",
                            "enum": ["python", "javascript", "bash"]
                        }
                    },
                    "required": ["code"]
                }
            },
            {
                "name": "generate_image",
                "description": "Generate an image from a text prompt",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "prompt": {
                            "type": "string",
                            "description": "Text prompt for image generation"
                        },
                        "provider": {
                            "type": "string",
                            "description": "Image generation provider",
                            "enum": ["stability_ai", "replicate", "huggingface"]
                        }
                    },
                    "required": ["prompt"]
                }
            }
        ]
    
    async def _execute_tool_calls(self, tool_calls) -> List[Dict[str, Any]]:
        """Execute tool calls requested by the AI"""
        results = []
        
        for tool_call in tool_calls:
            try:
                if tool_call.name == "web_search":
                    query = tool_call.args.get("query", "")
                    search_results = web_search_service.search(query, num_results=3)
                    results.append({
                        "tool": "web_search",
                        "query": query,
                        "results": search_results
                    })
                
                elif tool_call.name == "analyze_image":
                    # Placeholder for image analysis
                    description = tool_call.args.get("image_description", "")
                    results.append({
                        "tool": "analyze_image",
                        "description": description,
                        "result": "Image analysis would be performed here"
                    })
                
                elif tool_call.name == "solve_math":
                    problem = tool_call.args.get("problem", "")
                    # For now, we'll just acknowledge the request
                    results.append({
                        "tool": "solve_math",
                        "problem": problem,
                        "result": "Math problem would be solved here"
                    })
                    
                elif tool_call.name == "execute_code":
                    code = tool_call.args.get("code", "")
                    language = tool_call.args.get("language", "python")
                    
                    # Execute code based on language
                    if language == "python":
                        execution_result = code_execution_service.execute_python_code(code)
                    else:
                        execution_result = code_execution_service.execute_in_docker(code, language)
                        
                    results.append({
                        "tool": "execute_code",
                        "code": code,
                        "language": language,
                        "result": execution_result
                    })
                    
                elif tool_call.name == "generate_image":
                    prompt = tool_call.args.get("prompt", "")
                    provider = tool_call.args.get("provider", "stability_ai")
                    
                    # Generate image
                    image_result = image_generation_service.generate_image(prompt, provider)
                    results.append({
                        "tool": "generate_image",
                        "prompt": prompt,
                        "provider": provider,
                        "result": image_result
                    })
                    
            except Exception as e:
                results.append({
                    "tool": tool_call.name,
                    "error": str(e)
                })
        
        return results
    
    async def process_document(self, file_bytes: bytes, filename: str, file_type: str, 
                             conversation_id: str, user_id: str) -> str:
        """
        Process an uploaded document
        
        Args:
            file_bytes: Document file bytes
            filename: Name of the file
            file_type: Type of the file
            conversation_id: ID of the conversation
            user_id: ID of the user
            
        Returns:
            Response about the document processing
        """
        try:
            # Process the document
            document = document_service.process_document(file_bytes, filename, file_type)
            
            # Add to conversation
            doc_msg = Message(
                role="system", 
                content=f"Document processed: {document.filename}. Extracted text: {document.extracted_text[:500]}...",
                timestamp=datetime.now()
            )
            await memory_service.add_message_to_conversation(conversation_id, doc_msg)
            
            return f"I've processed your document '{filename}'. Here's a summary of what I found: {document.extracted_text[:300]}..."
        except Exception as e:
            error_msg = f"Sorry, I couldn't process your document: {str(e)}"
            error_message = Message(role="assistant", content=error_msg, timestamp=datetime.now())
            await memory_service.add_message_to_conversation(conversation_id, error_message)
            return error_msg

# Global instance
ai_agent = AIAgent()