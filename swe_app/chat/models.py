from django.conf import settings
from django.db import models


class Chat(models.Model):
    name = models.CharField(max_length=255, blank=True)  # optional chat name
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name or f"Chat {self.id}"

class ChatUser(models.Model):
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name='chat_users')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='user_chats')
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('chat', 'user')

    def __str__(self):
        return f"{self.user.username} in {self.chat}"

class Message(models.Model):
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_pinned = models.BooleanField(default=False)
    is_task = models.BooleanField(default=False)
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='replies')
    is_industry_news = models.BooleanField(default=False)
    is_announcement = models.BooleanField(default=False)
    is_logistics = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.sender.username}: {self.content[:30]}"

class Task(Message):
    removed_by = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='removed_messages')
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField()
    accepted_by = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='accepted_tasks')
    completed_by = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='completed_tasks', blank=True)

