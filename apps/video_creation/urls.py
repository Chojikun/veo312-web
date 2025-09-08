from django.urls import path
from . import views

app_name = 'video_creation'

urlpatterns = [
    path('create/', views.create_video, name='create_video'),
    path('create/submit/', views.submit_video_creation, name='submit_video_creation'),
    path('projects/', views.video_projects, name='video_projects'),
    path('project/<int:project_id>/', views.project_detail, name='project_detail'),
    path('api/status/<int:project_id>/', views.get_project_status, name='get_project_status'),
]



