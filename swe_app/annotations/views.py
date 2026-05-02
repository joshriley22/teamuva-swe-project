from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model
from files.models import FileUpload
from .models import Annotation, FileShare
from .forms import AnnotationForm, ShareFileForm

User = get_user_model()


def _user_can_access(file, user):
    if file.user == user:
        return True, True
    share = FileShare.objects.filter(file=file, shared_with=user).first()
    if share:
        return True, share.can_annotate
    return False, False


def annotate_file(request, file_id):
    file = get_object_or_404(FileUpload, id=file_id)
    can_view, can_annotate = _user_can_access(file, request.user)

    if not can_view:
        return redirect('uploads')

    if request.method == 'POST' and can_annotate:
        if 'delete_annotation_id' in request.POST:
            ann = get_object_or_404(Annotation, id=request.POST['delete_annotation_id'], author=request.user)
            ann.delete()
        elif 'resolve_id' in request.POST:
            ann = get_object_or_404(Annotation, id=request.POST['resolve_id'])
            ann.resolved = True
            ann.save()
        elif 'unresolve_id' in request.POST:
            ann = get_object_or_404(Annotation, id=request.POST['unresolve_id'])
            ann.resolved = False
            ann.save()
        elif 'parent_id' in request.POST:
            parent = get_object_or_404(Annotation, id=request.POST['parent_id'])
            Annotation.objects.create(
                file=file,
                author=request.user,
                content=request.POST.get('content', ''),
                parent=parent,
                highlighted_text=request.POST.get('highlighted_text') or '',
            )
        else:
            ann_form = AnnotationForm(request.POST)
            if ann_form.is_valid():
                annotation = ann_form.save(commit=False)
                annotation.file = file
                annotation.author = request.user
                annotation.save()
        return redirect('annotate_file', file_id=file_id)

    ann_form = AnnotationForm() if can_annotate else None
    annotations = file.annotations.filter(parent=None).select_related('author').prefetch_related('replies__author')

    return render(request, "uploads/annotate.html", {
        'file': file,
        'annotations': annotations,
        'ann_form': ann_form,
        'can_annotate': can_annotate,
        'is_owner': file.user == request.user,
    })


def share_file(request, file_id):
    file = get_object_or_404(FileUpload, id=file_id, user=request.user)
    same_cio = User.objects.filter(cio=request.user.cio).exclude(id=request.user.id).exclude(status='user_admin')

    if request.method == 'POST':
        if 'revoke_all' in request.POST:
            FileShare.objects.filter(file=file).delete()

        elif 'revoke_share_id' in request.POST:
            share = get_object_or_404(FileShare, id=request.POST['revoke_share_id'], file=file)
            share.delete()

        elif 'share_group' in request.POST:
            group = request.POST['share_group']
            if group == 'exec':
                users = same_cio.filter(status='officer')
            elif group == 'members':
                users = same_cio.filter(status='member')
            else:  # 'all'
                users = same_cio
            for user in users:
                FileShare.objects.update_or_create(
                    file=file,
                    shared_with=user,
                    defaults={
                        'shared_by': request.user,
                        'can_annotate': True,
                    }
                )

        elif 'unshare_group' in request.POST:
            group = request.POST['unshare_group']
            if group == 'exec':
                users = same_cio.filter(status='officer')
            elif group == 'members':
                users = same_cio.filter(status='member')
            else:  # 'all'
                users = same_cio
            FileShare.objects.filter(file=file, shared_with__in=users).delete()

        else:
            form = ShareFileForm(request.POST)
            if form.is_valid():
                try:
                    target_user = same_cio.get(username=form.cleaned_data['username'])
                    FileShare.objects.update_or_create(
                        file=file,
                        shared_with=target_user,
                        defaults={
                            'shared_by': request.user,
                            'can_annotate': form.cleaned_data['can_annotate'],
                        }
                    )
                except User.DoesNotExist:
                    form.add_error('username', 'No user in your CIO with that username.')
                    shares = FileShare.objects.filter(file=file).select_related('shared_with')
                    candidates = same_cio.order_by('username')
                    return render(request, "uploads/share.html", {'file': file, 'form': form, 'shares': shares, 'candidates': candidates})

        return redirect('share_file', file_id=file_id)

    form = ShareFileForm()
    shares = FileShare.objects.filter(file=file).select_related('shared_with')
    candidates = same_cio.order_by('username')
    return render(request, "uploads/share.html", {'file': file, 'form': form, 'shares': shares, 'candidates': candidates})