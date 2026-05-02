# Source / AI Citation
# Description: google_auth and google_callback functions — Google OAuth login flow
# AI Use: Generated with Claude (Anthropic) on 2026-03-12.
#   Prompt Summary: "Add Google login/auto signup if email isn't associated with existing account."
# Notes: Modified redirect targets and get_or_create defaults to match project user model.

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.http import HttpResponseForbidden
from django.conf import settings
from .models import User
from .forms import CustomUserCreationForm, ProfilePictureForm
from chat.models import Message, ChatUser, Task
import requests
import urllib.parse
from roles.models import CustomRole, CIO
from django.utils import timezone
from chat.models import Task


def dashboard(request):
    tasks = Task.objects.filter(chat__chat_users__user=request.user).exclude(removed_by=request.user).order_by("end_time")
    now = timezone.now()
    if request.user.status == 'user_admin':
    # if request.user.is_staff:
        return redirect('users_admin_dashboard')
    elif request.user.status == 'officer':
        officers = User.objects.filter(status='officer', is_active=True, cio=request.user.cio)
        members = User.objects.filter(status='member', is_active=True, is_approved=True, cio=request.user.cio)
        pending_members = User.objects.filter(status='member', is_active=True, is_approved=False, cio=request.user.cio)
        completed_ids = set(request.user.completed_tasks.values_list('id', flat=True))
        overdue_tasks = []
        today_tasks = []
        upcoming_tasks = []
        completed_tasks = []
        for task in tasks:
            if task.id in completed_ids:
                completed_tasks.append(task)
                continue
            if task.end_time.date() < timezone.localdate():
                overdue_tasks.append(task)
            elif task.end_time.date() == timezone.localdate():
                today_tasks.append(task)
            else:
                upcoming_tasks.append(task)

        custom_roles = CustomRole.objects.filter(cio=request.user.cio)
        return render(request, "users/dashboard/officer.html", {
            "officers": officers,
            "members": members,
            "pending_members": pending_members,
            "tasks": tasks,
            "overdue_tasks": overdue_tasks,
            "today_tasks": today_tasks,
            "upcoming_tasks": upcoming_tasks,
            "completed_tasks": completed_tasks,
            "now": now,
            "custom_roles": custom_roles,
        })
    else:
        officers = User.objects.filter(status='officer')
        members = User.objects.filter(status='member', is_active=True).exclude(id=request.user.id)
        completed_ids = set(request.user.completed_tasks.values_list('id', flat=True))
        overdue_tasks = []
        today_tasks = []
        upcoming_tasks = []
        completed_tasks = []
        for task in tasks:
            if task.id in completed_ids:
                completed_tasks.append(task)
                continue
            if task.end_time.date() < timezone.localdate():
                overdue_tasks.append(task)
            elif task.end_time.date() == timezone.localdate():
                today_tasks.append(task)
            else:
                upcoming_tasks.append(task)

        return render(request, "users/dashboard/member.html", {
            "officers": officers,
            "members": members,
            "tasks": tasks,
            "overdue_tasks": overdue_tasks,
            "today_tasks": today_tasks,
            "upcoming_tasks": upcoming_tasks,
            "completed_tasks": completed_tasks,
        })


def admin_dashboard(request):
    if request.user.status != 'user_admin':
        return redirect('users_login')

    cios = CIO.objects.all()
    selected_cio_id = request.GET.get('cio_id', '')
    selected_cio = None

    officers = User.objects.none()
    members = User.objects.none()

    if selected_cio_id:
        try:
            selected_cio = CIO.objects.get(id=selected_cio_id)
            officers = User.objects.filter(is_active=True, status='officer', cio=selected_cio)
            members = User.objects.filter(is_active=True, status='member', cio=selected_cio)
        except CIO.DoesNotExist:
            pass

    return render(request, 'users/dashboard/admin.html', {
        'officers': officers,
        'members': members,
        'cios': cios,
        'selected_cio': selected_cio,
        'selected_cio_id': selected_cio_id,
    })

def signup(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    return render(request, "users/registration/signup.html", {"form": form})

def pending_view(request):
    if request.user.cio is None:
        return redirect("users_pick_cio")
    if getattr(request.user, "is_approved", False) or request.user.status != 'member':
        return redirect("home")
    return render(request, "users/pending.html")


def pick_cio_view(request):
    if request.user.cio is not None:
        return redirect("home")
    if request.method == "POST":
        cio_id = request.POST.get("cio_id")
        if cio_id:
            try:
                request.user.cio = CIO.objects.get(id=cio_id)
                request.user.save()
                return redirect("users_pending")
            except CIO.DoesNotExist:
                pass
    return render(request, "users/pick_cio.html", {"cios": CIO.objects.all()})

def google_auth(request):
    """Redirect user to Google OAuth consent screen."""
    params = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "scope": "email profile",
        "response_type": "code",
    }
    url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(params)
    return redirect(url)


def google_callback(request):
    """Handle Google OAuth callback."""
    code = request.GET.get("code")
    if not code:
        return redirect("users_login")

    # Exchange code for tokens
    token_response = requests.post(
        "https://oauth2.googleapis.com/token",
        data={
            "code": code,
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "grant_type": "authorization_code",
        },
    )

    if token_response.status_code != 200:
        return redirect("users_login")

    access_token = token_response.json().get("access_token")

    # Get user info from Google
    user_info_response = requests.get(
        "https://www.googleapis.com/oauth2/v2/userinfo",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    if user_info_response.status_code != 200:
        return redirect("users_login")

    user_info = user_info_response.json()
    email = user_info.get("email")

    # Get or create user
    user, created = User.objects.get_or_create(
        email=email,
        defaults={
            "username": email.split("@")[0],
            "first_name": user_info.get("given_name", ""),
            "last_name": user_info.get("family_name", ""),
            "is_approved": False,
        },
    )

    # Log the user in
    login(request, user)
    return redirect("home")

def inbox(request):
    user_chats = ChatUser.objects.filter(user=request.user).select_related('chat').order_by('-chat__updated_at')
    chats = []
    for cu in user_chats:
        chat = cu.chat
        last_message = chat.messages.order_by('-timestamp').first()
        other_users = chat.chat_users.exclude(user=request.user).select_related('user')
        chats.append({
            'chat': chat,
            'last_message': last_message,
            'other_users': other_users,
        })
    all_users = User.objects.filter(cio=request.user.cio, is_active=True).exclude(id=request.user.id).exclude(status='user_admin')

    return render(request, 'users/inbox.html', {'chats': chats, 'all_users': all_users})

def filter_messages(request):

    chats = ChatUser.objects.filter(user=request.user).select_related('chat').order_by('-chat__updated_at')

    is_industry_news = request.GET.get("is_industry_news")
    is_announcement = request.GET.get("is_announcement")
    is_logistics = request.GET.get("is_logistics")

    chat_ids = []

    for cu in chats:
        chat = cu.chat
        cu_messages = chat.messages.all()

        if is_logistics:
            cu_messages = cu_messages.filter(is_logistics=True)
        if is_announcement:
            cu_messages = cu_messages.filter(is_announcement=True)
        if is_industry_news:
            cu_messages = cu_messages.filter(is_industry_news=True)

        if cu_messages.exists():
            chat_ids.append(chat.id)

    if is_industry_news or is_announcement or is_logistics:
        filtered_chats = chats.filter(chat_id__in=chat_ids)
    else:
        filtered_chats = chats

    chat_list = []
    for user_chat in filtered_chats:
        chat = user_chat.chat
        last_message = chat.messages.order_by('-timestamp').first()
        other_users = chat.chat_users.exclude(user=request.user)
        chat_list.append({
            "chat":chat,
            "last_message": last_message,
            "other_users":other_users,
        })

    all_users = User.objects.filter(cio=request.user.cio, is_active=True).exclude(id=request.user.id).exclude(status='user_admin')

    return render(request, "users/inbox.html", {
        "chats": chat_list,
        "all_users": all_users,
        "filters": {
            "is_logistics": is_logistics,
            "is_industry_news": is_industry_news,
            "is_announcement": is_announcement
        }
    })

def account_info(request):
    user = request.user
    first_name = user.first_name
    last_name = user.last_name
    email = user.email
    username = user.username

    profile_picture_form = ProfilePictureForm(instance=user)

    return render(request, 'users/account_info.html', {
        'first_name': first_name,
        'last_name': last_name,
        'email': email,
        'username': username,
        'position': user.status,
        'profile_picture_form': profile_picture_form,
    })

def update_account(request):
    if request.method == "POST":
        user = request.user
        user.first_name = request.POST.get("first_name")
        user.last_name = request.POST.get("last_name")
        user.email = request.POST.get("email")
        user.username = request.POST.get("username")
        user.available = request.POST.get("available")
        user.major = request.POST.get("major", "")
        user.bio = request.POST.get("bio", "")
        grad_year = request.POST.get("graduation_year", "").strip()
        user.graduation_year = int(grad_year) if grad_year.isdigit() else None
        user.save()

        return redirect('account_info')

    return render(request, 'users/account_info.html', {'position': user.status})


def update_profile_picture(request):
    if request.method == "POST":
        form = ProfilePictureForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
    return redirect('account_info')

def delete_account(request):
    if request.method == "POST":
        user = request.user
        logout(request)
        user.first_name = ''
        user.last_name = ''
        user.email = ''
        user.profile_picture = None
        user.available = ''
        user.is_active = False
        user.save()
        return redirect('users_login')
    return render(request, 'users/delete_account.html')

def remove_member(request, user_id):
    if request.user.status!='user_admin':
        return HttpResponseForbidden("You don't have permission to do this.")

    if request.method == "POST":
        member = get_object_or_404(User, id=user_id, status='member',is_active=True)
        member.is_active = False
        member.save()

    from django.urls import reverse
    cio_id = request.GET.get('cio_id', '')
    url = reverse('users_admin_dashboard')
    if cio_id:
        url += f'?cio_id={cio_id}'
    return redirect(url)

#Source: Amazon Q (Claude 3.7)
#Date: 4-6-2026
#Prompt: "for the remove_task button how would I make it execute function remove_task onclick"

def remove_task(request, task_id):
    if request.method == "POST":
        task = get_object_or_404(Task, id=task_id)
        if not task.removed_by.contains(request.user):
            task.removed_by.add(request.user)
    return redirect('home')


# Source / AI Citation
# Description: complete_task — toggles whether the requester has marked the task complete.
# AI Use: Generated with Claude (Anthropic) on 2026-04-28.
# Notes: Per-user via the new Task.completed_by M2M, so one member's completion doesn't hide
#   the task from other chat participants.
def complete_task(request, task_id):
    if request.method == "POST":
        task = get_object_or_404(Task, id=task_id)
        if task.completed_by.filter(id=request.user.id).exists():
            task.completed_by.remove(request.user)
        else:
            task.completed_by.add(request.user)
    return redirect('home')