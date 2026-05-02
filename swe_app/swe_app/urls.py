"""
URL configuration for swe_app project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('account/', include('users.urls')),
    path('chat/', include('chat.urls')),
    path('files/', include('files.urls')),
    path('announcements/', include('announcements.urls')),
    path('roles/', include('roles.urls')),
    path('calendar/', include('user_calendar.urls')),
    path('uploads/', include('annotations.urls')),
    path('portfolio/', include('portfolio.urls')),
]

# local vs production settings
# below are the urls that you want to be in local mode only
if settings.DEBUG:
    urlpatterns += [
        path('admin/', admin.site.urls)  # (don't allow admin in prod), only allow when DEBUG=True
    ]
