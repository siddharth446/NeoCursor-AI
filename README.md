# Personal AI Assistant (Grok 4 Level)

A powerful personal AI assistant with capabilities similar to Grok 4, featuring natural conversation in Hindi/English, web search, coding assistance, math/science expertise, image analysis, document processing, long-term memory, and dynamic tool usage.

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Flutter](https://img.shields.io/badge/flutter-3.10+-blue.svg)](https://flutter.dev/)

## 🌟 Key Features

### 🗣️ Multi-language Support
- Natural conversation in Hindi + English (Hinglish)
- Supports code-mixed languages seamlessly

### 🔍 Web Search Capability
- Real-time web search with latest information
- Dual provider support (Serper + Tavily) with fallback mechanism
- Structured result formatting

### 💻 Coding Assistance
- Safe code execution in isolated environments
- Support for multiple languages (Python, JavaScript, Bash)
- Docker-based sandboxing for enhanced security

### 🧮 Mathematical & Scientific Expertise
- Problem-solving capabilities
- Step-by-step solution explanation
- Integration with computational tools

### 🖼️ Image Processing
- Image analysis using Gemini Vision capabilities
- Image generation with multiple provider support
- Placeholder generation for demonstration

### 📄 Document Processing
- PDF text extraction and analysis
- Image file processing
- Cloud Storage integration for document management

### 🧠 Memory Management
- Long-term conversation history storage
- Context-aware responses
- Session management

### 🎙️ Voice Interface
- Speech-to-text conversion
- Text-to-speech output
- Voice command processing

## 🏗️ Technical Architecture

### Backend Stack
- **Framework**: FastAPI (Python)
- **AI Models**: Google Vertex AI (Gemini 1.5 Pro/Flash)
- **Database**: Google Firestore
- **Storage**: Google Cloud Storage
- **Containerization**: Docker
- **Deployment**: Google Cloud Run/Compute Engine

### Frontend Stack
- **Mobile**: Flutter (iOS/Android)
- **Web**: Flutter Web
- **Voice**: speech_to_text, flutter_tts packages

## 🚀 Quick Start

### Prerequisites
1. Google Cloud Account with billing enabled
2. Python 3.11+
3. Docker (optional but recommended)
4. Flutter SDK for mobile app

### Google Cloud Setup
1. Create a new Google Cloud Project
2. Enable the following APIs:
   - Vertex AI API
   - Cloud Firestore API
   - Cloud Storage API
   - Cloud Speech-to-Text API
   - Cloud Text-to-Speech API
3. Create service account keys and download the JSON file

### Environment Configuration
Update the values in `backend/.env`:
```env
GOOGLE_CLOUD_PROJECT_ID=your-project-id
GOOGLE_CLOUD_REGION=us-central1
VERTEX_AI_LOCATION=us-central1
GEMINI_MODEL_NAME=gemini-1.5-pro-001
GOOGLE_API_KEY=your-google-api-key
SERPER_API_KEY=your-serper-api-key
TAVILY_API_KEY=your-tavily-api-key
BUCKET_NAME=your-bucket-name
FIREBASE_CONFIG_PATH=path/to/service-account-key.json
```

### Installation

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   python backend/main.py
   ```

   Or using Docker:
   ```bash
   docker-compose up
   ```

### Flutter Mobile App

To run the Flutter app:
```bash
cd myai
flutter pub get
flutter run
```

## 🛠️ API Endpoints

- `GET /` - Health check
- `POST /chat` - Chat with the AI assistant
- `POST /upload-document` - Upload and process documents

## 📁 Project Structure

```
MyAI/
├── backend/
│   ├── agents/              # AI agent logic
│   ├── models/              # Data models
│   ├── services/            # Service integrations
│   ├── utils/               # Utility functions
│   ├── main.py             # Main application entry point
│   └── requirements.txt    # Python dependencies
├── deployment/
│   ├── DEPLOYMENT_GUIDE.md # Deployment instructions
│   └── SECURITY_GUIDE.md   # Security best practices
├── lib/
│   ├── models/             # Flutter data models
│   ├── screens/            # Flutter UI screens
│   └── services/           # Flutter services
├── android/                # Android project files
├── ios/                    # iOS project files
├── web/                    # Web project files
├── Dockerfile              # Docker configuration
├── docker-compose.yml      # Docker Compose configuration
├── pubspec.yaml            # Flutter dependencies
└── README.md               # Project documentation
```

## 🔒 Security

This project implements enterprise-grade security features:
- Service account-based authentication
- Encryption at rest and in transit
- VPC isolation
- Secure key management
- Rate limiting and monitoring

See [SECURITY_GUIDE.md](deployment/SECURITY_GUIDE.md) for detailed security implementation.

## 🚢 Deployment

The project supports multiple deployment options:
- Google Cloud Run (serverless)
- Google Compute Engine (virtual machines)
- Docker containers
- Hybrid cloud deployments

See [DEPLOYMENT_GUIDE.md](deployment/DEPLOYMENT_GUIDE.md) for detailed deployment instructions.

## 🤝 Contributing

Contributions are welcome! Please fork the repository and submit pull requests.

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Google Vertex AI Team for Gemini models
- Flutter Community for the amazing framework
- Open Source Community for various libraries and tools

## 📞 Support

For support, please open an issue on GitHub or contact the project maintainers.