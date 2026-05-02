from django.urls import path
from . import views

urlpatterns = [
    path('<int:chat_id>/', views.chat_view, name='chat'),
    path('start/', views.start_chat, name='start_chat'),
    path('pin/<int:message_id>/', views.pin_message, name='pin_message'),
    path('accept_invite/<int:message_id>/', views.accept_invite, name='accept_invite'),
    path('delete/<int:chat_id>/', views.delete_chat, name='delete_chat'),
    path('<int:chat_id>/messages/', views.messages_json, name='messages_json'),
]