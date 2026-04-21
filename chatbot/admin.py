from django.contrib import admin
from .models import Chat, Message, Document, RAGChat, RAGMessage


@admin.register(Chat)
class ChatAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'created_at', 'updated_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('title',)
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-updated_at',)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'chat', 'sender', 'created_at')
    list_filter = ('sender', 'created_at')
    search_fields = ('content',)
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('id', 'filename', 'file_type', 'uploaded_at')
    list_filter = ('file_type', 'uploaded_at')
    search_fields = ('filename',)
    readonly_fields = ('uploaded_at',)
    ordering = ('-uploaded_at',)

@admin.register(RAGChat)
class RAGChatAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'model_type', 'created_at', 'updated_at')
    list_filter = ('model_type', 'created_at', 'updated_at')
    search_fields = ('title',)
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-updated_at',)

@admin.register(RAGMessage)
class RAGMessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'chat', 'sender', 'created_at')
    list_filter = ('sender', 'created_at')
    search_fields = ('content',)
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)
