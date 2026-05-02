from django.urls import path
from . import views

urlpatterns = [
    path('assign/<int:user_id>/', views.assign_exec_role, name='assign_exec_role'),
    path('create/', views.create_custom_role, name='create_custom_role'),
    path('delete/<int:role_id>/', views.delete_custom_role, name='delete_custom_role'),
    path('promote/<int:user_id>/', views.promote_member, name='promote_member'),
    path('demote/<int:user_id>/', views.demote_officer, name='demote_officer'),
    path('cios/create/', views.create_cio, name='create_cio'),
    path('cios/<int:cio_id>/delete/', views.delete_cio, name='delete_cio'),
    path('approve/<int:user_id>/', views.approve_member, name='approve_member'),
    path('deny/<int:user_id>/', views.deny_member, name='deny_member'),
    path('ban/<int:user_id>/', views.ban_member, name='ban_member'),
]