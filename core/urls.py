from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from rag import views as rag_views

urlpatterns = [
    path('', TemplateView.as_view(template_name='landing.html'), name='home'),  # Set landing page as home
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('chatbot/', include('chatbot.urls')),
    path('rag-bot/', rag_views.rag_bot, name='rag_bot'),
    path('rag-bot/upload/', rag_views.upload_files, name='upload_files'),
    path('rag-bot/query/', rag_views.process_query, name='process_query'),
]