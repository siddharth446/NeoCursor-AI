# Project Structure

```mermaid
graph TB
    A[Personal AI Assistant] --> B[Backend - Python/FastAPI]
    A --> C[Frontend - Flutter]
    
    B --> B1[Main Server - main.py]
    B --> B2[Agents - ai_agent.py]
    B --> B3[Services]
    B --> B4[Models]
    B --> B5[Utils]
    
    B3 --> B31[Vertex AI Service]
    B3 --> B32[Web Search Service]
    B3 --> B33[Document Service]
    B3 --> B34[Memory Service]
    
    B4 --> B41[Chat Models]
    
    B5 --> B51[Config]
    
    C --> C1[Screens - chat_screen.dart]
    C --> C2[Models - message.dart]
    C --> C3[Services - api_service.dart]
    
    B1 --> D[(Google Cloud)]
    D --> D1[Vertex AI - Gemini Models]
    D --> D2[Firestore - Memory]
    D --> D3[Cloud Storage - Documents]
    D --> D4[Serper/Tavily - Web Search]
    
    C1 --> B1
```