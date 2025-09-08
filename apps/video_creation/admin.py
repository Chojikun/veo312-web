from django.contrib import admin
from .models import VideoProject, VideoGenerationLog


@admin.register(VideoProject)
class VideoProjectAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'status', 'created_at', 'updated_at']
    list_filter = ['status', 'created_at', 'updated_at']
    search_fields = ['title', 'description', 'prompt_text']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20
    
    fieldsets = (
        ('Project Information', {
            'fields': ('user', 'title', 'description', 'status')
        }),
        ('Video Generation', {
            'fields': ('prompt_text', 'image', 'video_url', 'gcp_bucket_path')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(VideoGenerationLog)
class VideoGenerationLogAdmin(admin.ModelAdmin):
    list_display = ['project', 'status', 'message', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['project__title', 'message']
    readonly_fields = ['created_at']
    list_per_page = 50
    
    fieldsets = (
        ('Log Information', {
            'fields': ('project', 'status', 'message')
        }),
        ('API Response', {
            'fields': ('api_response',),
            'classes': ('collapse',)
        }),
        ('Timestamp', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )



