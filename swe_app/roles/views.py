from django.shortcuts import redirect, get_object_or_404
from django.http import HttpResponseForbidden
from django.urls import reverse
from users.models import User
from .models import CustomRole, CIO

def assign_exec_role(request, user_id):
    if request.user.status != 'officer':
        return HttpResponseForbidden()
    if request.method == "POST":
        officer = get_object_or_404(User, id=user_id, status='officer', cio=request.user.cio)
        exec_role = request.POST.get("exec_role", "")

        if exec_role.startswith("custom_"):
            try:
                custom_id = int(exec_role.replace("custom_", ""))
                custom_role = get_object_or_404(CustomRole, id=custom_id, cio=request.user.cio)
                officer.custom_role = custom_role
                officer.exec_role = ""
                officer.save()
            except (ValueError, Exception):
                pass
        elif exec_role:
            officer.exec_role = exec_role
            officer.custom_role = None
            officer.save()
        else:
            officer.exec_role = ""
            officer.custom_role = None
            officer.save()

    return redirect('users_dashboard')

def create_custom_role(request):
    if request.user.status != 'officer':
        return HttpResponseForbidden()
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        if name and request.user.cio is not None:
            CustomRole.objects.get_or_create(name=name, cio=request.user.cio)
    return redirect('users_dashboard')

def delete_custom_role(request, role_id):
    if request.user.status != 'officer':
        return HttpResponseForbidden()
    if request.method == "POST":
        CustomRole.objects.filter(id=role_id, cio=request.user.cio).delete()
    return redirect('users_dashboard')

def promote_member(request, user_id):
    if request.user.status != 'user_admin':
        return HttpResponseForbidden()
    if request.method == "POST":
        member = get_object_or_404(User, id=user_id, status='member')
        member.status = 'officer'
        member.save()
    cio_id = request.GET.get('cio_id', '')
    url = reverse('users_admin_dashboard')
    if cio_id:
        url += f'?cio_id={cio_id}'
    return redirect(url)

def demote_officer(request, user_id):
    if request.user.status != 'user_admin':
        return HttpResponseForbidden()
    if request.method == "POST":
        officer = get_object_or_404(User, id=user_id, status='officer')
        if officer == request.user:
            return HttpResponseForbidden("You cannot demote yourself.")
        officer.status = 'member'
        officer.exec_role = ""
        officer.custom_role = None
        officer.save()
    cio_id = request.GET.get('cio_id', '')
    url = reverse('users_admin_dashboard')
    if cio_id:
        url += f'?cio_id={cio_id}'
    return redirect(url)


def approve_member(request, user_id):
    if request.user.status != 'officer':
        return HttpResponseForbidden()
    if request.method == "POST":
        member = get_object_or_404(User, id=user_id, status='member', cio=request.user.cio)
        member.is_approved = True
        member.save()
    return redirect('users_dashboard')


def deny_member(request, user_id):
    if request.user.status != 'officer':
        return HttpResponseForbidden()
    if request.method == "POST":
        member = get_object_or_404(User, id=user_id, status='member', cio=request.user.cio)
        member.is_active = False
        member.save()
    return redirect('users_dashboard')


def ban_member(request, user_id):
    if request.user.status != 'officer':
        return HttpResponseForbidden()
    if request.method == "POST":
        member = get_object_or_404(User, id=user_id, status='member', cio=request.user.cio)
        if member == request.user:
            return HttpResponseForbidden("You cannot ban yourself.")
        member.is_active = False
        member.save()
    return redirect('users_dashboard')


def create_cio(request):
    if request.user.status != 'user_admin':
        return HttpResponseForbidden()
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        if name and not CIO.objects.filter(name__iexact=name).exists():
            CIO.objects.create(name=name)
    return redirect('users_admin_dashboard')


def delete_cio(request, cio_id):
    if request.user.status != 'user_admin':
        return HttpResponseForbidden()
    if request.method == "POST":
        CIO.objects.filter(id=cio_id).delete()
    return redirect('users_admin_dashboard')