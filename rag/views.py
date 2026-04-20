from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render
from .models import UploadedFile
from .services.ollama import process_with_ollama
from .services.grok import process_with_groq
from django.contrib.auth.decorators import login_required

# File upload view
@login_required
@csrf_exempt
def upload_files(request):
    if request.method == 'POST':
        uploaded_files = request.FILES.getlist('file')
        for file in uploaded_files:
            UploadedFile.objects.create(file=file, user=request.user)
        return JsonResponse({'message': 'Files uploaded successfully'})
    return JsonResponse({'error': 'Invalid request'}, status=400)

# Process query view
@login_required
@csrf_exempt
def process_query(request):
    if request.method == 'POST':
        query = request.POST.get('query')
        ai_tool = request.POST.get('ai_tool')

        # Fetch all uploaded files for the current user
        files = UploadedFile.objects.filter(user=request.user)

        if not files.exists():
            return JsonResponse({'response': 'You have not uploaded any files yet.'})

        # Process query based on selected AI tool
        if ai_tool == 'ollama':
            response = process_with_ollama(query, files)
        elif ai_tool == 'groq':
            response = process_with_groq(query, files)
        else:
            return JsonResponse({'error': 'Invalid AI tool selected'}, status=400)

        return JsonResponse({'response': response})
    return JsonResponse({'error': 'Invalid request'}, status=400)

# RAG Bot page view
def rag_bot(request):
    return render(request, 'rag_bot.html')
