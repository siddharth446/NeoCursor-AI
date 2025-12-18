import 'dart:math';
import 'package:flutter/material.dart';
import 'package:flutter_markdown/flutter_markdown.dart';
import 'package:file_picker/file_picker.dart';
import 'package:speech_to_text/speech_to_text.dart' as stt;
import 'package:flutter_tts/flutter_tts.dart';
import 'package:animate_do/animate_do.dart';
import 'package:myai/models/message.dart';
import 'package:myai/services/api_service.dart';

class ChatScreen extends StatefulWidget {
  @override
  _ChatScreenState createState() => _ChatScreenState();
}

class _ChatScreenState extends State<ChatScreen> {
  final TextEditingController _textController = TextEditingController();
  final ScrollController _scrollController = ScrollController();
  final List<Message> _messages = [];
  bool _isSending = false;
  String _sessionId = '';
  String _userId = '';
  
  // Voice recognition
  late stt.SpeechToText _speech;
  bool _isListening = false;
  
  // Text to speech
  late FlutterTts _flutterTts;
  bool _isSpeaking = false;

  @override
  void initState() {
    super.initState();
    // Generate session and user IDs
    _sessionId = 'session_${DateTime.now().millisecondsSinceEpoch}';
    _userId = 'user_${Random().nextInt(100000)}';
    
    // Initialize speech recognition
    _speech = stt.SpeechToText();
    
    // Initialize text to speech
    _flutterTts = FlutterTts();
    _flutterTts.setLanguage("en-US");
    _flutterTts.setPitch(1.0);
    _flutterTts.setSpeechRate(0.5);
    
    // Add welcome message
    _messages.add(Message(
      id: '1',
      content: 'Hello! I\'m your personal AI assistant. How can I help you today?',
      sender: 'assistant',
      timestamp: DateTime.now(),
    ));
  }

  @override
  void dispose() {
    _textController.dispose();
    _scrollController.dispose();
    super.dispose();
  }

  // Send a message to the AI assistant
  void _sendMessage() async {
    if (_textController.text.isEmpty || _isSending) return;

    setState(() {
      _isSending = true;
    });

    // Add user message to the list
    final userMessage = Message(
      id: DateTime.now().millisecondsSinceEpoch.toString(),
      content: _textController.text,
      sender: 'user',
      timestamp: DateTime.now(),
    );

    setState(() {
      _messages.add(userMessage);
      _textController.clear();
    });

    // Scroll to bottom
    _scrollToBottom();

    try {
      // Send message to AI assistant
      final response = await ApiService.sendMessage(_messages, _sessionId, _userId);

      // Add AI response to the list
      final aiMessage = Message(
        id: DateTime.now().millisecondsSinceEpoch.toString(),
        content: response,
        sender: 'assistant',
        timestamp: DateTime.now(),
      );

      setState(() {
        _messages.add(aiMessage);
      });

      // Scroll to bottom
      _scrollToBottom();
      
      // Speak the response
      _speakText(response);
    } catch (e) {
      // Show error message
      final errorMessage = Message(
        id: DateTime.now().millisecondsSinceEpoch.toString(),
        content: 'Sorry, I encountered an error: $e',
        sender: 'assistant',
        timestamp: DateTime.now(),
      );

      setState(() {
        _messages.add(errorMessage);
      });

      // Scroll to bottom
      _scrollToBottom();
    } finally {
      setState(() {
        _isSending = false;
      });
    }
  }

  // Upload a document
  void _uploadDocument() async {
    final result = await FilePicker.platform.pickFiles();

    if (result != null) {
      setState(() {
        _isSending = true;
      });

      try {
        final response = await ApiService.uploadDocument(
          result.files.single.path!,
          _sessionId,
          _userId,
        );

        // Add response to the chat
        final docMessage = Message(
          id: DateTime.now().millisecondsSinceEpoch.toString(),
          content: response,
          sender: 'assistant',
          timestamp: DateTime.now(),
        );

        setState(() {
          _messages.add(docMessage);
        });

        // Scroll to bottom
        _scrollToBottom();
      } catch (e) {
        final errorMessage = Message(
          id: DateTime.now().millisecondsSinceEpoch.toString(),
          content: 'Sorry, I couldn\'t process your document: $e',
          sender: 'assistant',
          timestamp: DateTime.now(),
        );

        setState(() {
          _messages.add(errorMessage);
        });

        // Scroll to bottom
        _scrollToBottom();
      } finally {
        setState(() {
          _isSending = false;
        });
      }
    }
  }

  // Start voice recognition
  void _startListening() async {
    if (!_isListening) {
      bool available = await _speech.initialize(
        onStatus: (val) => print('onStatus: $val'),
        onError: (val) => print('onError: $val'),
      );
      
      if (available) {
        setState(() => _isListening = true);
        _speech.listen(
          onResult: (val) => setState(() {
            _textController.text = val.recognizedWords;
            if (val.hasConfidenceRating && val.confidence > 0) {
              print('Confidence: ${val.confidence}');
            }
          }),
        );
      }
    } else {
      setState(() => _isListening = false);
      _speech.stop();
      
      // Send the recognized text
      if (_textController.text.isNotEmpty) {
        _sendMessage();
      }
    }
  }

  // Speak text using TTS
  void _speakText(String text) async {
    setState(() => _isSpeaking = true);
    await _flutterTts.speak(text);
    setState(() => _isSpeaking = false);
  }

  // Stop speaking
  void _stopSpeaking() async {
    await _flutterTts.stop();
    setState(() => _isSpeaking = false);
  }

  // Scroll to the bottom of the chat
  void _scrollToBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scrollController.hasClients) {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Personal AI Assistant'),
        backgroundColor: Theme.of(context).colorScheme.primary,
        foregroundColor: Colors.white,
        actions: [
          IconButton(
            icon: Icon(_isSpeaking ? Icons.volume_off : Icons.volume_up),
            onPressed: _isSpeaking ? _stopSpeaking : null,
          ),
        ],
      ),
      body: Column(
        children: [
          Expanded(
            child: ListView.builder(
              controller: _scrollController,
              itemCount: _messages.length,
              itemBuilder: (context, index) {
                final message = _messages[index];
                return _buildMessageBubble(message);
              },
            ),
          ),
          _isSending
              ? Padding(
                  padding: EdgeInsets.all(8.0),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      CircularProgressIndicator(),
                      SizedBox(width: 10),
                      Text('Thinking...'),
                    ],
                  ),
                )
              : Container(),
          _buildInputArea(),
        ],
      ),
    );
  }

  // Build a message bubble
  Widget _buildMessageBubble(Message message) {
    final isUser = message.sender == 'user';
    return Align(
      alignment: isUser ? Alignment.centerRight : Alignment.centerLeft,
      child: Container(
        margin: EdgeInsets.symmetric(vertical: 4, horizontal: 8),
        padding: EdgeInsets.all(12),
        decoration: BoxDecoration(
          color: isUser
              ? Theme.of(context).colorScheme.primary
              : Theme.of(context).colorScheme.secondary.withOpacity(0.1),
          borderRadius: BorderRadius.circular(12),
        ),
        child: message.imageUrl != null
            ? _buildImageMessage(message)
            : Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  if (message.isVoiceMessage)
                    Icon(
                      Icons.mic,
                      size: 16,
                      color: isUser 
                          ? Colors.white 
                          : Theme.of(context).colorScheme.onSurface,
                    ),
                  MarkdownBody(
                    data: message.content,
                    selectable: true,
                  ),
                ],
              ),
      ),
    );
  }

  // Build image message
  Widget _buildImageMessage(Message message) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text('🖼️ Image Generated'),
        SizedBox(height: 8),
        Container(
          height: 200,
          width: 200,
          decoration: BoxDecoration(
            color: Colors.grey[300],
            borderRadius: BorderRadius.circular(8),
          ),
          child: Center(
            child: Text('Image Preview'),
          ),
        ),
        SizedBox(height: 8),
        Text(
          message.content,
          style: TextStyle(fontSize: 12),
        ),
      ],
    );
  }

  // Build the input area
  Widget _buildInputArea() {
    return Padding(
      padding: EdgeInsets.all(8.0),
      child: Row(
        children: [
          IconButton(
            icon: Icon(Icons.attach_file),
            onPressed: _isSending ? null : _uploadDocument,
          ),
          IconButton(
            icon: Icon(_isListening ? Icons.mic_none : Icons.mic),
            onPressed: _isSending ? null : _startListening,
            color: _isListening ? Colors.red : null,
          ),
          Expanded(
            child: TextField(
              controller: _textController,
              decoration: InputDecoration(
                hintText: 'Type your message...',
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(20),
                ),
              ),
              onSubmitted: (_) => _sendMessage(),
            ),
          ),
          IconButton(
            icon: Icon(Icons.send),
            onPressed: _isSending ? null : _sendMessage,
          ),
        ],
      ),
    );
  }
}