from django.shortcuts import render, redirect, get_object_or_404
from .models import FileUpload
from .forms import FileUploadForm
from annotations.models import FileShare

def upload_delete(request):
    if request.method == 'POST':
        #Delete code
        #checks to see if this is a delete request
        if 'delete_id' in request.POST:
            file_id = request.POST.get('delete_id')
            file_to_delete = get_object_or_404(FileUpload, id=file_id, user=request.user)
            file_to_delete.delete()
            return redirect('uploads')
        # Source / AI Citation
        # Description: Rename code — owner-only display-name change. Doesn't touch the underlying S3 object.
        # AI Use: Generated with Claude (Anthropic) on 2026-04-27.
        if 'rename_id' in request.POST:
            file_id = request.POST.get('rename_id')
            new_name = (request.POST.get('new_name') or '').strip()
            if new_name:
                file_to_rename = get_object_or_404(FileUpload, id=file_id, user=request.user)
                file_to_rename.name = new_name[:255]
                file_to_rename.save()
            return redirect('uploads')
        #upload code
        form = FileUploadForm(request.POST, request.FILES)
        if form.is_valid():
            file_upload = form.save(commit=False)
            file_upload.user = request.user
            file_upload.name = request.FILES['file'].name
            file_upload.save()
            return redirect('uploads')
    else:
        form = FileUploadForm()

    files = FileUpload.objects.filter(user=request.user).order_by('-uploaded_at')
    shared_files = FileShare.objects.filter(
        shared_with=request.user
    ).select_related('file', 'shared_by')
    return render(request, "uploads/uploads.html", {'form': form, 'files': files, 'shared_files': shared_files,})

