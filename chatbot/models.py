from django.db import models


class Chat(models.Model):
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