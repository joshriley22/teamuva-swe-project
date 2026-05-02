from django.urls import path
from . import views

urlpatterns = [
    path('', views.announcements, name='announcements'),
    path('<int:pk>/pin/', views.pin_announcement, name='announcement_pin'),
]
