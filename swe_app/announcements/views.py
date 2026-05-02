from django.shortcuts import render, redirect, get_object_or_404
from .models import Announcement
from .forms import AnnouncementForm


def announcements(request):
    if request.method == 'POST' and request.user.status == 'officer' and request.user.cio is not None:
        form = AnnouncementForm(request.POST)
        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.created_by = request.user
            announcement.cio = request.user.cio
            announcement.save()
            return redirect('announcements')
    else:
        form = AnnouncementForm()

    qs = Announcement.objects.filter(cio=request.user.cio)
    if request.user.status != 'officer':
        qs = qs.filter(restricted_to_officers=False)

    return render(request, 'announcements/announcements.html', {
        'announcements': qs,
        'form': form,
    })


def pin_announcement(request, pk):
    if request.user.status == 'officer':
        announcement = get_object_or_404(Announcement, pk=pk, cio=request.user.cio)
        announcement.pinned = not announcement.pinned
        announcement.save()
    return redirect('announcements')