from django.urls import path
from . import views

urlpatterns = [
    path('', views.user_calendar, name='user_calendar'),
]
