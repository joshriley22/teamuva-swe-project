# Source / AI Citation
# Description: linkify_files template filter — converts the same [name](url) markdown the chat
#   uses for file attachments into clickable .file-chip anchors so task content rendered on the
#   dashboards (and anywhere else outside the chat iframe) shows real chips, not raw markdown.
# AI Use: Generated with Claude (Anthropic) on 2026-04-28.
# Notes: Mirrors the client-side linkifyText() in templates/users/chat.html.

import re
from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

register = template.Library()

_MARKDOWN_LINK = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')
_URL = re.compile(r'(https?://[^\s<]+)')
_PLACEHOLDER = re.compile(r'@@FILELINK@@(\d+)@@')


@register.filter(name='linkify_files')
def linkify_files(value):
    """Render [name](url) and bare URLs as clickable HTML, safe-marked."""
    if not value:
        return ''
    text = escape(value)

    placeholders = []

    def stash(match):
        name, url = match.group(1), match.group(2)
        if not url.startswith(('http://', 'https://')):
            return match.group(0)
        placeholders.append(
            f'<a href="{url}" target="_blank" rel="noopener" class="file-chip">{name}</a>'
        )
        return f'@@FILELINK@@{len(placeholders) - 1}@@'

    text = _MARKDOWN_LINK.sub(stash, text)
    text = _URL.sub(r'<a href="\1" target="_blank" rel="noopener">\1</a>', text)
    text = _PLACEHOLDER.sub(lambda m: placeholders[int(m.group(1))], text)
    return mark_safe(text)
