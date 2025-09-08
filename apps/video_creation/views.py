import json
import requests
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import VideoProject, VideoGenerationLog
from .services import Veo3Service, GCPStorageService


@login_required
def create_video(request):
    """Display the video creation form."""
    return render(request, 'video_creation/create_video.html')


@login_required
@require_http_methods(["POST"])
def submit_video_creation(request):
    """Handle video creation form submission."""
    try:
        title = request.POST.get('title', '')
        description = request.POST.get('description', '')
        prompt_text = request.POST.get('prompt_text', '')
        image = request.FILES.get('image')
        
        if not prompt_text:
            messages.error(request, 'Prompt text is required.')
            return redirect('video_creation:create_video')
        
        # Create video project
        project = VideoProject.objects.create(
            user=request.user,
            title=title or f"Video Project {VideoProject.objects.count() + 1}",
            description=description,
            prompt_text=prompt_text,
            image=image,
            status='pending'
        )
        
        # Log the creation
        VideoGenerationLog.objects.create(
            project=project,
            status='pending',
            message='Video creation request submitted'
        )
        
        # Start video generation process (async)
        from .tasks import generate_video_task
        generate_video_task.delay(project.id)
        
        messages.success(request, 'Video creation started! You can check the progress in your projects.')
        return redirect('video_creation:project_detail', project_id=project.id)
        
    except Exception as e:
        messages.error(request, f'Error creating video: {str(e)}')
        return redirect('video_creation:create_video')


@login_required
def video_projects(request):
    """Display user's video projects."""
    projects = VideoProject.objects.filter(user=request.user)
    context = {
        'projects': projects,
    }
    return render(request, 'video_creation/projects.html', context)


@login_required
def project_detail(request, project_id):
    """Display detailed view of a video project."""
    project = get_object_or_404(VideoProject, id=project_id, user=request.user)
    logs = project.logs.all().order_by('-created_at')
    
    context = {
        'project': project,
        'logs': logs,
    }
    return render(request, 'video_creation/project_detail.html', context)


@login_required
def get_project_status(request, project_id):
    """API endpoint to get project status."""
    project = get_object_or_404(VideoProject, id=project_id, user=request.user)
    
    return JsonResponse({
        'status': project.status,
        'video_url': project.video_url,
        'updated_at': project.updated_at.isoformat(),
    })



