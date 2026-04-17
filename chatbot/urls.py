from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='home'),

    path('api/chats/', views.chats_list, name='chats_list'),

    # FIX: must support DELETE (same endpoint)
    path('api/chats/<int:chat_id>/', views.chat_detail_api, name='chat_detail_api'),

    path('api/chats/<int:chat_id>/send/', views.send_message, name='send_message'),
    path('chat/<int:chat_id>/', views.index, name='chat_page'),
]