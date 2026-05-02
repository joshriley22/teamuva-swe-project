from django.urls import path
from . import views

urlpatterns = [
    path('<int:file_id>/annotate/', views.annotate_file, name='annotate_file'),
    path('<int:file_id>/share/', views.share_file, name='share_file'),
]