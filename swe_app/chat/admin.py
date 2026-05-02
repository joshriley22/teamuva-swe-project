from django.contrib import admin
from .models import Chat, ChatUser, Message


# @admin.register(Chat)
# class ChatAdmin(admin.ModelAdmin):
#     list_display = ('name', 'created_at', 'updated_at')
#
# @admin.register(ChatUser)
# class ChatUserAdmin(admin.ModelAdmin):
#     list_display = ('user', 'chat', 'joined_at')
#
# @admin.register(Message)
# class MessageAdmin(admin.ModelAdmin):
#     list_display = ('sender', 'chat', 'content', 'timestamp')  # 'chat' replaces 'receiver'
#     search_fields = ('content', 'sender__username', 'chat__name')
#     list_filter = ('timestamp', 'chat', 'is_logistics','is_announcement','is_industry_news')