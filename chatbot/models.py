from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Chat(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chats', null=True)
    title = models.CharField(max_length=255, default="New Chat")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class Message(models.Model):
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name='messages')
    sender = models.CharField(max_length=10, choices=[('user', 'User'), ('bot', 'Bot')])
    content = models.TextField()

    # NEW: model tracking (simple / api / llama / gpt)
    model_type = models.CharField(max_length=50, default="llama3")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']


# RAG Bot Models
class Document(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='documents', null=True)
    file = models.FileField(upload_to='documents/')
    filename = models.CharField(max_length=255)
    file_type = models.CharField(max_length=50)
    content = models.TextField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.filename


class RAGChat(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rag_chats', null=True)
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='rag_chats')
    title = models.CharField(max_length=255, default="RAG Chat")
    model_type = models.CharField(max_length=50, choices=[('ollama', 'Ollama'), ('groq', 'Groq')], default='ollama')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.title} - {self.document.filename}"


class RAGMessage(models.Model):
    chat = models.ForeignKey(RAGChat, on_delete=models.CASCADE, related_name='rag_messages')
    sender = models.CharField(max_length=10, choices=[('user', 'User'), ('bot', 'Bot')])
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']