import os
import json
from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file
import requests
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import Chat, Message
from openai import OpenAI
import google.generativeai as genai
from groq import Groq
from django.conf import settings
from .services.ollama import generate_response_local, generate_response_api
from .services.openai import generate_response_openai
from .services.gemini import generate_response_gemini
from .services.grok import generate_response_groq
from .prompts import (
    SYSTEM_PROMPT_SIMPLE,
    SYSTEM_PROMPT_API,
    SYSTEM_PROMPT_OPENAI,
    SYSTEM_PROMPT_GEMINI,
    SYSTEM_PROMPT_GROQ,
)
from django.contrib.auth.decorators import login_required

# Load environment variables from .env file
load_dotenv()

# Replace hardcoded values with environment variables
OLLAMA_API_KEY = os.getenv("OLLAMA_API_KEY")
OPEN_AI_API_KEY = os.getenv("OPEN_AI_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_PROJECT_NAME = os.getenv("GEMINI_PROJECT_NAME")
GEMINI_PROJECT_NUMBER = os.getenv("GEMINI_PROJECT_NUMBER")

client = OpenAI(api_key=OPEN_AI_API_KEY)  # Initialize OpenAI client with API 
client_groq = Groq(api_key=GROQ_API_KEY)
genai.configure(api_key=GEMINI_API_KEY)
# ------------------------
# UI PAGE
# ------------------------
@login_required
def index(request, chat_id=None):
    return render(request, "chat/index.html", {
        "chat_id": chat_id
    })


# ------------------------
# CHAT LIST + CREATE
# ------------------------
@require_http_methods(["GET", "POST"])
def chats_list(request):

    # GET ALL CHATS
    if request.method == "GET":
        chats = Chat.objects.all().order_by("-updated_at")

        return JsonResponse([
            {
                "id": c.id,
                "title": c.title,
                "updated_at": c.updated_at.isoformat()
            }
            for c in chats
        ], safe=False)

    # CREATE CHAT
    data = json.loads(request.body or "{}")
    chat = Chat.objects.create(title=data.get("title", "New Chat"))

    return JsonResponse({
        "id": chat.id,
        "title": chat.title
    })


# ------------------------
# GET CHAT MESSAGES
# ------------------------
@require_http_methods(["GET", "DELETE"])
def chat_detail_api(request, chat_id):

    chat = get_object_or_404(Chat, id=chat_id)

    # GET CHAT MESSAGES
    if request.method == "GET":
        messages = chat.messages.all()

        return JsonResponse({
            "id": chat.id,
            "title": chat.title,
            "messages": [
                {
                    "id": m.id,
                    "sender": m.sender,
                    "content": m.content,
                    "model_type": m.model_type,
                }
                for m in messages
            ]
        })

    # DELETE CHAT (IMPORTANT for your base.html)
    if request.method == "DELETE":
        chat.delete()
        return JsonResponse({"status": "deleted"})
# ------------------------
# SEND MESSAGE (MAIN LOGIC)
# ------------------------
@csrf_exempt
@require_http_methods(["POST"])
def send_message(request, chat_id):

    chat = get_object_or_404(Chat, id=chat_id)
    data = json.loads(request.body)

    user_message = data.get("message")
    mode = data.get("mode", "simple")   # 👈 BOT SELECTOR

    if not user_message:
        return JsonResponse({"error": "Empty message"}, status=400)

    # Save user message
    Message.objects.create(
        chat=chat,
        sender="user",
        content=user_message,
        model_type="user"
    )

    bot_reply = ""
    model_used = ""

    if mode == "simple":
        result = generate_response_local(user_message)
        bot_reply = result["response"]
        model_used = result["model"]

    elif mode == "api":
        result = generate_response_api(user_message, OLLAMA_API_KEY)
        bot_reply = result["response"]
        model_used = result["model"]

    elif mode == "openai":
        result = generate_response_openai(user_message, OPEN_AI_API_KEY)
        bot_reply = result["response"]
        model_used = result["model"]

    elif mode == "gemini":
        result = generate_response_gemini(user_message, GEMINI_API_KEY)
        bot_reply = result["response"]
        model_used = result["model"]

    elif mode == "groq":
        result = generate_response_groq(user_message, GROQ_API_KEY)
        bot_reply = result["response"]
        model_used = result["model"]

    # Save bot message
    Message.objects.create(
        chat=chat,
        sender="bot",
        content=bot_reply,
        model_type=model_used
    )

    # AUTO TITLE
    if chat.title == "New Chat":
        chat.title = user_message[:40]
        chat.save()

    return JsonResponse({
        "reply": bot_reply,
        "chat_id": chat.id
    })

def get_chat_messages(chat):
    """
    Helper function to retrieve chat messages as a list of dictionaries.
    """
    return [
        {
            "id": m.id,
            "sender": m.sender,
            "content": m.content,
            "model_type": m.model_type,
        }
        for m in chat.messages.all()
    ]

def create_chat_response(chat):
    """
    Helper function to create a JSON response for a chat object.
    """
    return {
        "id": chat.id,
        "title": chat.title,
        "updated_at": chat.updated_at.isoformat(),
    }