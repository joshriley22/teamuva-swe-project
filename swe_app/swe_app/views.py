"""
views which don't really belong to a subapp should go here
"""

from django.shortcuts import render, redirect

def home(request):
    if request.user.is_authenticated:
        if request.user.status == 'user_admin':
            return redirect('users_admin_dashboard')
        return redirect('users_dashboard')
    return render(request, "swe_app/home.html")