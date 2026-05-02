from django.contrib import admin
from .models import FileUpload

# @admin.register(FileUpload)
# class FileUploadAdmin(admin.ModelAdmin):
#     list_display = ('name', 'user', 'uploaded_at', 'file')
#     list_filter = ('uploaded_at', 'user')
#     search_fields = ('name', 'uploaded_at', 'file')
