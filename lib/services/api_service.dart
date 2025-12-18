import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:myai/models/message.dart';

class ApiService {
  static const String baseUrl = 'http://localhost:8000';
  static const String chatEndpoint = '$baseUrl/chat';
  static const String uploadEndpoint = '$baseUrl/upload-document';

  // Send a message to the AI assistant
  static Future<String> sendMessage(List<Message> messages, String sessionId, String userId) async {
    try {
      final response = await http.post(
        Uri.parse(chatEndpoint),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'messages': messages.map((m) => {
            'role': m.sender == 'user' ? 'user' : 'assistant',
            'content': m.content,
          }).toList(),
          'session_id': sessionId,
          'user_id': userId,
        }),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        return data['response'];
      } else {
        throw Exception('Failed to send message: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error sending message: $e');
    }
  }

  // Upload a document
  static Future<String> uploadDocument(String filePath, String sessionId, String userId) async {
    try {
      final uri = Uri.parse(uploadEndpoint);
      final request = http.MultipartRequest('POST', uri)
        ..fields['session_id'] = sessionId
        ..fields['user_id'] = userId
        ..files.add(await http.MultipartFile.fromPath('file', filePath));

      final response = await request.send();
      final responseBody = await response.stream.bytesToString();

      if (response.statusCode == 200) {
        final data = jsonDecode(responseBody);
        return data['response'];
      } else {
        throw Exception('Failed to upload document: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error uploading document: $e');
    }
  }

  // Send a voice message (converted to text)
  static Future<String> sendVoiceMessage(String text, String sessionId, String userId) async {
    // For now, we'll just send it as a regular message
    // In the future, we could add special handling for voice messages
    final message = Message(
      id: DateTime.now().millisecondsSinceEpoch.toString(),
      content: text,
      sender: 'user',
      timestamp: DateTime.now(),
      isVoiceMessage: true,
    );
    
    return sendMessage([message], sessionId, userId);
  }
}