from celery import shared_task
from django.conf import settings
from .models import VideoProject, VideoGenerationLog
from .services import Veo3Service, GCPStorageService, VertexAIService
import os
import time


@shared_task
def generate_video_task(project_id):
    """
    Celery task to generate video using VEO 3 API.
    """
    try:
        project = VideoProject.objects.get(id=project_id)
        project.status = 'processing'
        project.save()
        
        # Log processing start
        VideoGenerationLog.objects.create(
            project=project,
            status='processing',
            message='Starting video generation process'
        )
        
        # Initialize services
        veo3_service = Veo3Service()
        gcp_service = GCPStorageService()
        vertex_service = VertexAIService()
        
        # Upload image to GCP if provided
        image_url = None
        if project.image:
            try:
                image_path = project.image.path
                destination_path = f"video_images/{project.id}_{project.image.name}"
                image_url = gcp_service.upload_file(image_path, destination_path)
                
                VideoGenerationLog.objects.create(
                    project=project,
                    status='processing',
                    message=f'Image uploaded to GCP: {image_url}'
                )
            except Exception as e:
                VideoGenerationLog.objects.create(
                    project=project,
                    status='error',
                    message=f'Error uploading image: {str(e)}'
                )
        
        # Enhance prompt using Vertex AI
        try:
            enhanced_prompt = vertex_service.generate_text_prompt(
                project.prompt_text,
                project.description
            )
            
            VideoGenerationLog.objects.create(
                project=project,
                status='processing',
                message='Prompt enhanced using Vertex AI'
            )
        except Exception as e:
            # Fallback to original prompt if Vertex AI fails
            enhanced_prompt = project.prompt_text
            VideoGenerationLog.objects.create(
                project=project,
                status='warning',
                message=f'Vertex AI enhancement failed, using original prompt: {str(e)}'
            )
        
        # Generate video using VEO 3 API
        try:
            generation_response = veo3_service.generate_video(
                prompt_text=enhanced_prompt,
                image_path=image_url,
                duration=10
            )
            
            generation_id = generation_response.get('generation_id')
            
            VideoGenerationLog.objects.create(
                project=project,
                status='processing',
                message=f'Video generation started with ID: {generation_id}',
                api_response=generation_response
            )
            
            # Poll for completion
            max_attempts = 60  # 5 minutes with 5-second intervals
            attempt = 0
            
            while attempt < max_attempts:
                time.sleep(5)
                attempt += 1
                
                try:
                    status_response = veo3_service.get_generation_status(generation_id)
                    status = status_response.get('status')
                    
                    VideoGenerationLog.objects.create(
                        project=project,
                        status='processing',
                        message=f'Generation status check {attempt}: {status}',
                        api_response=status_response
                    )
                    
                    if status == 'completed':
                        video_url = status_response.get('video_url')
                        
                        # Download and upload to GCP
                        if video_url:
                            try:
                                import requests
                                video_response = requests.get(video_url, timeout=300)
                                video_response.raise_for_status()
                                
                                # Upload to GCP
                                destination_path = f"generated_videos/{project.id}_video.mp4"
                                gcp_video_url = gcp_service.upload_file_from_memory(
                                    video_response.content,
                                    destination_path,
                                    'video/mp4'
                                )
                                
                                # Update project
                                project.video_url = gcp_video_url
                                project.gcp_bucket_path = destination_path
                                project.status = 'completed'
                                project.save()
                                
                                VideoGenerationLog.objects.create(
                                    project=project,
                                    status='completed',
                                    message=f'Video generation completed successfully: {gcp_video_url}'
                                )
                                
                                return f"Video generation completed: {gcp_video_url}"
                                
                            except Exception as e:
                                project.status = 'failed'
                                project.save()
                                
                                VideoGenerationLog.objects.create(
                                    project=project,
                                    status='failed',
                                    message=f'Error downloading/uploading video: {str(e)}'
                                )
                                return f"Error downloading/uploading video: {str(e)}"
                        
                    elif status == 'failed':
                        project.status = 'failed'
                        project.save()
                        
                        error_message = status_response.get('error', 'Unknown error')
                        VideoGenerationLog.objects.create(
                            project=project,
                            status='failed',
                            message=f'Video generation failed: {error_message}',
                            api_response=status_response
                        )
                        return f"Video generation failed: {error_message}"
                    
                except Exception as e:
                    VideoGenerationLog.objects.create(
                        project=project,
                        status='error',
                        message=f'Error checking generation status: {str(e)}'
                    )
            
            # Timeout
            project.status = 'failed'
            project.save()
            
            VideoGenerationLog.objects.create(
                project=project,
                status='failed',
                message='Video generation timed out'
            )
            return "Video generation timed out"
            
        except Exception as e:
            project.status = 'failed'
            project.save()
            
            VideoGenerationLog.objects.create(
                project=project,
                status='failed',
                message=f'VEO 3 API error: {str(e)}'
            )
            return f"VEO 3 API error: {str(e)}"
            
    except VideoProject.DoesNotExist:
        return f"Project {project_id} not found"
    except Exception as e:
        return f"Unexpected error: {str(e)}"



