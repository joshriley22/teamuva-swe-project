import json
from datetime import timedelta
from django.shortcuts import render
from chat.models import Task

#Source: Amazon Q (Claude 3.7)
#Date: 4-6-2026
#Prompt: "how would I create a calendar in the user_calendar.html"

# Source / AI Citation
# Description: Send raw task content (markdown links intact) so the popover JS can render
#   file attachments as clickable anchors instead of stripped-and-lost text.
# AI Use: Generated with Claude (Anthropic) on 2026-04-28.


def user_calendar(request):
    tasks = Task.objects.filter(chat__chat_users__user=request.user).select_related('chat')

    events = []

    for t in tasks:
        start = t.start_time.date() if t.start_time else t.end_time.date()
        end = t.end_time.date()
        current = start
        while current <= end:
            events.append({'title': t.content or '', 'date': current.strftime('%Y-%m-%d')})
            current += timedelta(days=1)

    return render(request, 'user_calendar/user_calendar.html', {
        'events_json': json.dumps(events)
    })
