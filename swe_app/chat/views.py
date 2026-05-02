from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib import messages as flash
from .models import Chat, Message, ChatUser, Task
from users.models import User
from django.utils import timezone
from django.views.decorators.clickjacking import xframe_options_exempt
from django.db.models import Count

@xframe_options_exempt
def chat_view(request, chat_id):
    chat = get_object_or_404(Chat, id=chat_id)

    if not chat.chat_users.filter(user=request.user).exists():
        flash.error(request, "You don't have access to that chat.")
        return redirect('inbox')

    # Sending a new message
    if request.method == "POST":
        content = request.POST.get("content")
        parent_id = request.POST.get("parent_id") or None
        if content:
            if 'submit-times' in request.POST:
                start_time = request.POST.get('start_time') or None
                end_time = request.POST.get('end_time')
                Task.objects.create(
                    chat=chat,
                    sender=request.user,
                    content=content,
                    parent_id=parent_id,
                    is_task=True,
                    timestamp=timezone.now(),
                    end_time=end_time,
                    start_time=start_time,
                    is_logistics= "is_logistics" in request.POST,
                    is_industry_news= "is_industry_news" in request.POST,
                    is_announcement= "is_announcement" in request.POST,
                )
            else:
                Message.objects.create(
                    chat=chat,
                    sender=request.user,
                    content=content,
                    parent_id = parent_id,
                    is_task=False,
                    timestamp=timezone.now(),
                    is_logistics= "is_logistics" in request.POST,
                    is_industry_news= "is_industry_news" in request.POST,
                    is_announcement= "is_announcement" in request.POST,
                )

            # Source / AI Citation
            # Description: Auto-share any FileUpload referenced via /uploads/<id>/annotate/ in the
            #   message content with every other chat participant, so the file chip in the chat
            #   actually opens for them instead of redirecting to /uploads/. Sender must own the
            #   file or already have it shared with them.
            # AI Use: Generated with Claude (Anthropic) on 2026-04-27.
            import re
            from django.db.models import Q
            from files.models import FileUpload
            from annotations.models import FileShare
            for match in re.finditer(r'/uploads/(\d+)/annotate/', content):
                file_id = match.group(1)
                f = FileUpload.objects.filter(id=file_id).filter(
                    Q(user=request.user) | Q(shares__shared_with=request.user)
                ).first()
                if not f:
                    continue
                for cu in chat.chat_users.exclude(user=request.user):
                    if cu.user_id == f.user_id:
                        continue  # skip the file's own owner
                    FileShare.objects.get_or_create(
                        file=f,
                        shared_with=cu.user,
                        defaults={'shared_by': request.user, 'can_annotate': True},
                    )
        # Source / AI Citation
        # Description: Return JSON instead of re-rendering the full template for AJAX form submissions.
        # AI Use: Generated with Claude Sonnet 4.6 on 2026-04-18.
        #   Prompt: "Convert the chat message send form to use fetch() so the page doesn't reload,
        #            and poll every 500ms for new messages."
        # Notes: Checked via X-Requested-With header set by the fetch() call in chat.html.
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'status': 'ok'})
        # return redirect('chat', chat_id=chat.id)  # refresh page to see new message

    # Get all messages in this chat ordered by timestamp
    messages = list(chat.messages.order_by("timestamp").select_related('task'))

    for msg in messages:
        if msg.is_task:
            msg.task._start_time = msg.task.start_time

    is_logistics = "is_logistics" in request.GET
    is_industry_news = "is_industry_news" in request.GET
    is_announcement = "is_announcement" in request.GET
    any_filter = is_logistics or is_industry_news or is_announcement

    # Source / AI Citation
    # Description: Group consecutive non-matching messages into collapsible "hidden run" blocks
    #   when a tag filter is active, so users can still expand to see context between matches.
    # AI Use: Generated with Claude (Anthropic) on 2026-04-27.
    def matches(m):
        if is_logistics and not m.is_logistics:
            return False
        if is_industry_news and not m.is_industry_news:
            return False
        if is_announcement and not m.is_announcement:
            return False
        return True

    message_blocks = []
    if any_filter:
        hidden_run = []
        for msg in messages:
            if matches(msg):
                if hidden_run:
                    message_blocks.append({'type': 'hidden', 'messages': hidden_run})
                    hidden_run = []
                message_blocks.append({'type': 'message', 'message': msg})
            else:
                hidden_run.append(msg)
        if hidden_run:
            message_blocks.append({'type': 'hidden', 'messages': hidden_run})
    else:
        message_blocks = [{'type': 'message', 'message': m} for m in messages]

    pinned_messages = chat.messages.filter(is_pinned=True).order_by("timestamp")
    other_users = chat.chat_users.exclude(user=request.user).select_related('user')
    from files.models import FileUpload
    from django.db.models import Q
    # Files I own, plus files that have been shared with me — both attachable in chat.
    user_files = FileUpload.objects.filter(
        Q(user=request.user) | Q(shares__shared_with=request.user)
    ).distinct().order_by('-uploaded_at')

    context = {
        "chat": chat,
        "messages": messages,
        "message_blocks": message_blocks,
        "pinned_messages": pinned_messages,
        "other_users": other_users,
        "user": request.user,
        "any_filter": any_filter,
        "user_files": user_files,
        "filters": {
            "is_logistics": is_logistics,
            "is_industry_news": is_industry_news,
            "is_announcement": is_announcement,
        },
    }
    return render(request, "users/chat.html", context)



def pin_message(request, message_id):
    if request.method == "POST":
        message = get_object_or_404(Message, id=message_id)
        if message.chat.chat_users.filter(user=request.user).exists():
            message.is_pinned = not message.is_pinned
            message.save()
    return redirect('chat', chat_id=message.chat.id)


def start_chat(request):
    """
    Start a new chat (1-on-1 or group) with selected users.
    Expects POST with 'user_ids' (list of user IDs to include in the chat).
    """
    if request.method != "POST":
        return redirect('users_dashboard')

    current_user = request.user
    # Get list of user IDs from POST; only allow chats within the same CIO,
    # and never include user_admins (they don't participate in app features).
    user_ids = request.POST.getlist('user_ids')
    users_to_add = User.objects.filter(
        id__in=user_ids,
        cio=current_user.cio,
        is_active=True,
    ).exclude(status='user_admin')

    if not users_to_add.exists():
        return redirect('inbox')

    # Include current user in the chat
    all_users = list(users_to_add) + [current_user]
    all_user_ids = set(u.id for u in all_users)

    # Check if chat already exists
    existing_chats = Chat.objects.annotate(
        num_users=Count('chat_users')
    ).filter(num_users=len(all_users))

    for user in all_users:
        existing_chats = existing_chats.filter(chat_users__user=user)

    existing_chats = existing_chats.distinct()

    if existing_chats.exists():
        chat = existing_chats.first()
        return redirect(f"/account/inbox/?chat_id={chat.id}")

    # Create a new chat
    chat_name = " & ".join([u.username for u in all_users])
    chat = Chat.objects.create(name=f"Chat: {chat_name}")

    # Add users to ChatUser
    ChatUser.objects.bulk_create([
        ChatUser(chat=chat, user=user) for user in all_users
    ])

    return redirect(f"/account/inbox/?chat_id={chat.id}")

def accept_invite(request, message_id):
    task = get_object_or_404(Task, id=message_id)
    if request.method == "POST":
        task.accepted_by.add(request.user)
    return redirect('chat', chat_id=task.chat.id)

def delete_chat(request, chat_id):
    """
    Removes the requesting user from a chat. The chat itself is only deleted
    once no participants remain, so leaving a chat doesn't wipe it for
    everyone else.
    """
    if request.method == "POST":
        chat = get_object_or_404(Chat, id=chat_id)
        membership = chat.chat_users.filter(user=request.user)
        if membership.exists():
            membership.delete()
            if not chat.chat_users.exists():
                chat.delete()
    return redirect('inbox')


# Source / AI Citation
# Description: JSON polling endpoint that returns messages with id > last_id for real-time chat updates.
# AI Use: Generated with Claude Sonnet 4.6 on 2026-04-18.
#   Prompt: "Add a JSON endpoint that returns messages since a given last_id so the frontend
#            can poll every 500ms for new messages without a full page reload."
# Notes: Mirrors the filter logic (is_logistics, is_industry_news, is_announcement) from chat_view.
#        Uses try/except for Task MTI lookup since select_related does not cover child table joins.
def messages_json(request, chat_id):
    chat = get_object_or_404(Chat, id=chat_id)
    if not chat.chat_users.filter(user=request.user).exists():
        return JsonResponse({'error': 'forbidden'}, status=403)

    last_id = int(request.GET.get('last_id', 0))
    messages_qs = (
        chat.messages
        .filter(id__gt=last_id)
        .order_by('timestamp')
        .select_related('sender', 'parent', 'parent__sender')
    )

    if request.GET.get('is_logistics'):
        messages_qs = messages_qs.filter(is_logistics=True)
    if request.GET.get('is_industry_news'):
        messages_qs = messages_qs.filter(is_industry_news=True)
    if request.GET.get('is_announcement'):
        messages_qs = messages_qs.filter(is_announcement=True)

    data = []
    for msg in messages_qs:
        entry = {
            'id': msg.id,
            'sender': msg.sender.username,
            'content': msg.content,
            'timestamp': msg.timestamp.strftime('%H:%M'),
            'is_task': msg.is_task,
            'is_pinned': msg.is_pinned,
            'is_industry_news': msg.is_industry_news,
            'is_announcement': msg.is_announcement,
            'is_logistics': msg.is_logistics,
            'parent': None,
            'task': None,
        }
        if msg.parent:
            entry['parent'] = {
                'id': msg.parent.id,
                'sender': msg.parent.sender.username,
                'content': msg.parent.content[:40],
            }
        if msg.is_task:
            try:
                task = msg.task
                entry['task'] = {
                    'start_time': task.start_time.isoformat() if task.start_time else None,
                    'accepted_by': list(task.accepted_by.values_list('username', flat=True)),
                }
            except Task.DoesNotExist:
                pass
        data.append(entry)

    return JsonResponse({'messages': data})