from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing_page, name='landing'),
    
    path('chat/', views.index, name='home'),
    path('chat/<int:chat_id>/', views.index, name='chat_page'),

    path('api/chats/', views.chats_list, name='chats_list'),

    # FIX: must support DELETE (same endpoint)
    path('api/chats/<int:chat_id>/', views.chat_detail_api, name='chat_detail_api'),

    path('api/chats/<int:chat_id>/send/', views.send_message, name='send_message'),
    
    # RAG Bot Routes
    path('rag/', views.rag_index, name='rag_home'),
    path('rag/<int:chat_id>/', views.rag_index, name='rag_chat_page'),
    
    path('api/rag/upload/', views.rag_upload_document, name='rag_upload'),
    path('api/rag/chats/', views.rag_chats_list, name='rag_chats_list'),
    path('api/rag/chats/<int:chat_id>/', views.rag_chat_detail_api, name='rag_chat_detail'),
    path('api/rag/chats/<int:chat_id>/send/', views.rag_send_message, name='rag_send_message'),
    path('api/rag/documents/', views.rag_documents_list, name='rag_documents_list'),
    path('api/rag/documents/<int:document_id>/reprocess/', views.rag_reprocess_document, name='rag_reprocess'),
]