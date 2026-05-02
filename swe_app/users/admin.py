from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group
from .models import User, ExecutiveDetails

try:
    admin.site.unregister(Group)
except admin.sites.NotRegistered:
    pass

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'status', 'is_staff')
    list_filter = ('status', 'is_staff', 'is_superuser')
    fieldsets = UserAdmin.fieldsets + (
        ('Officer Status', {'fields': ('status',)}),
    )

    def has_delete_permission(self, request, obj = None):
        return False
    def has_add_permission(self, request):
        return False
    def has_change_permission(self, request, obj = None):
        return False
    def has_view_permission(self, request, obj = None):
        return True

@admin.register(ExecutiveDetails)
class ExecutiveDetailsAdmin(admin.ModelAdmin):
    list_display = ('user', 'role')
