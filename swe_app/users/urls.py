from django.urls import path, include
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('login/', auth_views.LoginView.as_view(template_name='users/registration/login.html'), name='users_login'),
    path('logout/', auth_views.LogoutView.as_view(), name='users_logout'),
    path('signup/', views.signup, name='users_signup'),
    path('pending/', views.pending_view, name='users_pending'),
    path('pick-cio/', views.pick_cio_view, name='users_pick_cio'),
    path('google/auth/', views.google_auth, name='users_google_auth'),
    path('google/callback/', views.google_callback, name='users_google_callback'),
    path('dashboard/', views.dashboard, name='users_dashboard'),
    path('admin-dashboard/', views.admin_dashboard, name='users_admin_dashboard'),
    path('inbox/', views.inbox, name='inbox'),
    path('inbox/filter/', views.filter_messages, name='filter_messages'),
    path('account_info/', views.account_info, name='account_info'),
    path('account_info/update/', views.update_account, name='update_account'),
    path('account_info/update_profile_picture/', views.update_profile_picture, name='update_profile_picture'),
    path('members/<int:user_id>/remove/', views.remove_member, name='remove_member'),
    path('remove-task/<int:task_id>/', views.remove_task, name='remove_task'),
    path('complete-task/<int:task_id>/', views.complete_task, name='complete_task'),
    path('account_info/delete/', views.delete_account, name='delete_account'),
]