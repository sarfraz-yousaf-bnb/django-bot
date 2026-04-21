import os
import json
from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file
import requests
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from .models import Chat, Message, Document, RAGChat, RAGMessage
from openai import OpenAI
# import google.generativeai as genai  # Temporarily commented out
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
# genai.configure(api_key=GEMINI_API_KEY)
# ------------------------
# LANDING PAGE
# ------------------------
def landing_page(request):
    return render(request, "landing.html")

# ------------------------
# UI PAGE
# ------------------------
@login_required(login_url='login')
def index(request, chat_id=None):
    return render(request, "chat/index.html", {
        "chat_id": chat_id
    })


# ------------------------
# CHAT LIST + CREATE
# ------------------------
@login_required(login_url='login')
@require_http_methods(["GET", "POST"])
def chats_list(request):

    # GET ALL CHATS
    if request.method == "GET":
        chats = Chat.objects.filter(user=request.user).order_by("-updated_at")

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
    chat = Chat.objects.create(user=request.user, title=data.get("title", "New Chat"))

    return JsonResponse({
        "id": chat.id,
        "title": chat.title
    })


# ------------------------
# GET CHAT MESSAGES
# ------------------------
@login_required(login_url='login')
@require_http_methods(["GET", "DELETE"])
def chat_detail_api(request, chat_id):
    chat = get_object_or_404(Chat, id=chat_id, user=request.user)
    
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
                }
                for m in messages
            ]
        })
    
    if request.method == "DELETE":
        chat.delete()
        return JsonResponse({"status": "deleted"})


# ------------------------
# SEND MESSAGE (MAIN LOGIC)
# ------------------------
@login_required(login_url='login')
@csrf_exempt
@require_http_methods(["POST"])
def send_message(request, chat_id):

    chat = get_object_or_404(Chat, id=chat_id, user=request.user)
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


# ------------------------
# RAG BOT VIEWS
# ------------------------
@login_required(login_url='login')
def rag_index(request, chat_id=None):
    return render(request, "rag/index.html", {
        "chat_id": chat_id
    })


@login_required(login_url='login')
@require_http_methods(["GET", "POST"])
def rag_upload_document(request):
    if request.method == "POST":
        file = request.FILES.get('file')
        if not file:
            return JsonResponse({"error": "No file uploaded"}, status=400)
        
        # Read file content based on file type
        file_content = ""
        file_type = file.name.split('.')[-1].lower()
        
        try:
            if file_type in ['txt', 'md']:
                file_content = file.read().decode('utf-8')
            elif file_type == 'pdf':
                # Try to extract PDF content using PyPDF2
                try:
                    import PyPDF2
                    pdf_reader = PyPDF2.PdfReader(file)
                    file_content = ""
                    for page in pdf_reader.pages:
                        file_content += page.extract_text() + "\n"
                    if not file_content.strip():
                        file_content = "PDF could not be extracted. The PDF might be scanned or password-protected."
                except ImportError:
                    file_content = "PDF processing library not installed. Please install PyPDF2: pip install PyPDF2"
                except Exception as e:
                    file_content = f"Error extracting PDF: {str(e)}"
            elif file_type == 'docx':
                # Try to extract Word document content using python-docx
                try:
                    import docx
                    doc = docx.Document(file)
                    file_content = "\n".join([paragraph.text for paragraph in doc.paragraphs])
                    if not file_content.strip():
                        file_content = "Word document is empty or could not be read."
                except ImportError:
                    file_content = "Word document processing library not installed. Please install python-docx: pip install python-docx"
                except Exception as e:
                    file_content = f"Error extracting Word document: {str(e)}"
            elif file_type == 'doc':
                # Older Word format - need additional library
                file_content = "Old .doc format not supported. Please save as .docx and try again."
            else:
                file_content = file.read().decode('utf-8', errors='ignore')
        except Exception as e:
            file_content = f"Error reading file: {str(e)}"
        
        # Create document
        document = Document.objects.create(
            user=request.user,
            file=file,
            filename=file.name,
            file_type=file_type,
            content=file_content
        )
        
        # Create a new RAG chat for this document
        rag_chat = RAGChat.objects.create(
            user=request.user,
            document=document,
            title=f"Chat about {file.name[:30]}"
        )
        
        return JsonResponse({
            "document_id": document.id,
            "chat_id": rag_chat.id,
            "filename": document.filename,
            "content_preview": file_content[:200] if file_content else "No content"
        })
    
    return JsonResponse({"error": "Invalid request"}, status=400)


@login_required(login_url='login')
@require_http_methods(["GET", "POST"])
def rag_chats_list(request):
    if request.method == "GET":
        chats = RAGChat.objects.filter(user=request.user).order_by("-updated_at")
        return JsonResponse([
            {
                "id": c.id,
                "title": c.title,
                "document": c.document.filename,
                "model_type": c.model_type,
                "updated_at": c.updated_at.isoformat()
            }
            for c in chats
        ], safe=False)
    
    # Create new RAG chat with document selection
    if request.method == "POST":
        data = json.loads(request.body or "{}")
        document_id = data.get("document_id")
        model_type = data.get("model_type", "ollama")
        
        if not document_id:
            return JsonResponse({"error": "Document ID required"}, status=400)
        
        document = get_object_or_404(Document, id=document_id)
        chat = RAGChat.objects.create(
            user=request.user,
            document=document,
            title=data.get("title", f"Chat about {document.filename[:30]}"),
            model_type=model_type
        )
        
        return JsonResponse({
            "id": chat.id,
            "title": chat.title
        })


@login_required(login_url='login')
@require_http_methods(["GET", "DELETE"])
def rag_chat_detail_api(request, chat_id):
    chat = get_object_or_404(RAGChat, id=chat_id, user=request.user)
    
    if request.method == "GET":
        messages = chat.rag_messages.all()
        return JsonResponse({
            "id": chat.id,
            "title": chat.title,
            "document": {
                "id": chat.document.id,
                "filename": chat.document.filename,
                "content": chat.document.content
            },
            "model_type": chat.model_type,
            "messages": [
                {
                    "id": m.id,
                    "sender": m.sender,
                    "content": m.content,
                }
                for m in messages
            ]
        })
    
    if request.method == "DELETE":
        chat.delete()
        return JsonResponse({"status": "deleted"})


@login_required(login_url='login')
@csrf_exempt
@require_http_methods(["POST"])
def rag_send_message(request, chat_id):
    chat = get_object_or_404(RAGChat, id=chat_id, user=request.user)
    data = json.loads(request.body)
    
    user_message = data.get("message")
    if not user_message:
        return JsonResponse({"error": "Empty message"}, status=400)
    
    # Save user message
    rag = RAGMessage.objects.create(
        chat=chat,
        sender="user",
        content=user_message
    )
    # print(rag, "::::::::::::::::::")
    # Get document content for RAG
    document_content = chat.document.content
    # print(document_content)
    # Check if document has actual content
    if not document_content or "processing required" in document_content.lower() or "library not installed" in document_content.lower():
        bot_reply = f"The document '{chat.document.filename}' could not be processed properly. {document_content}"
    else:
        # Build RAG prompt with more context
        rag_prompt = f"""You are a helpful assistant answering questions based on a document. 

DOCUMENT NAME: {chat.document.filename}
DOCUMENT CONTENT:
{document_content[:8000]}

USER QUESTION: {user_message}

INSTRUCTIONS:
1. Answer the question based ONLY on the document content provided above.
2. If the answer is not in the document, clearly state that the information is not available in the document.
3. Be specific and reference details from the document when possible.
4. If the document contains a resume or profile, extract relevant information like name, experience, skills, etc.
5. Provide a clear and concise answer.

Answer:"""
        
        # Generate response based on model type
        bot_reply = ""
        if chat.model_type == "ollama":
            result = generate_response_local(rag_prompt)
            bot_reply = result["response"]
        elif chat.model_type == "groq":
            result = generate_response_groq(rag_prompt, GROQ_API_KEY)
            bot_reply = result["response"]
        else:
            bot_reply = "Error: Invalid model type"
    
    # Save bot message
    RAGMessage.objects.create(
        chat=chat,
        sender="bot",
        content=bot_reply
    )
    
    # Update chat title if it's the default
    if chat.title == f"Chat about {chat.document.filename[:30]}":
        chat.title = user_message[:40]
        chat.save()
    
    return JsonResponse({
        "reply": bot_reply,
        "chat_id": chat.id
    })


@login_required(login_url='login')
@require_http_methods(["GET"])
def rag_documents_list(request):
    documents = Document.objects.filter(user=request.user).order_by("-uploaded_at")
    return JsonResponse([
        {
            "id": d.id,
            "filename": d.filename,
            "file_type": d.file_type,
            "uploaded_at": d.uploaded_at.isoformat(),
            "content_preview": d.content[:200] if d.content else "No content"
        }
        for d in documents
    ], safe=False)


@login_required(login_url='login')
@require_http_methods(["POST"])
def rag_reprocess_document(request, document_id):
    document = get_object_or_404(Document, id=document_id, user=request.user)
    
    try:
        file_content = ""
        file_type = document.file_type
        
        # Re-read the file
        with document.file.open('rb') as f:
            if file_type in ['txt', 'md']:
                file_content = f.read().decode('utf-8')
            elif file_type == 'pdf':
                try:
                    import PyPDF2
                    pdf_reader = PyPDF2.PdfReader(f)
                    file_content = ""
                    for page in pdf_reader.pages:
                        file_content += page.extract_text() + "\n"
                    if not file_content.strip():
                        file_content = "PDF could not be extracted. The PDF might be scanned or password-protected."
                except Exception as e:
                    file_content = f"Error extracting PDF: {str(e)}"
            elif file_type == 'docx':
                try:
                    import docx
                    doc = docx.Document(f)
                    file_content = "\n".join([paragraph.text for paragraph in doc.paragraphs])
                    if not file_content.strip():
                        file_content = "Word document is empty or could not be read."
                except Exception as e:
                    file_content = f"Error extracting Word document: {str(e)}"
            else:
                file_content = f.read().decode('utf-8', errors='ignore')
        
        # Update document content
        document.content = file_content
        document.save()
        
        return JsonResponse({
            "success": True,
            "content_preview": file_content[:200] if file_content else "No content"
        })
    except Exception as e:
        return JsonResponse({
            "success": False,
            "error": str(e)
        }, status=400)