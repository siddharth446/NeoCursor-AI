class Message {
  final String id;
  final String content;
  final String sender; // 'user' or 'assistant'
  final DateTime timestamp;
  final bool isVoiceMessage; // Indicates if the message was sent via voice
  final String? imageUrl; // URL for image messages

  Message({
    required this.id,
    required this.content,
    required this.sender,
    required this.timestamp,
    this.isVoiceMessage = false,
    this.imageUrl,
  });
}