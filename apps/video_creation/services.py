import os
import json
import requests
from django.conf import settings
from google.cloud import storage
from google.cloud import aiplatform
from google.auth import default


class Veo3Service:
    """Service for interacting with VEO 3 API."""
    
    def __init__(self):
        self.api_key = settings.VEO3_API_KEY
        self.api_url = settings.VEO3_API_URL
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
    
    def generate_video(self, prompt_text, image_path=None, duration=10):
        """
        Generate video using VEO 3 API.
        
        Args:
            prompt_text (str): Text prompt for video generation
            image_path (str): Optional path to reference image
            duration (int): Video duration in seconds
            
        Returns:
            dict: API response with video generation details
        """
        payload = {
            'prompt': prompt_text,
            'duration': duration,
            'quality': 'high',
            'style': 'cinematic'
        }
        
        if image_path:
            payload['reference_image'] = image_path
        
        try:
            response = requests.post(
                f"{self.api_url}/generate",
                headers=self.headers,
                json=payload,
                timeout=300
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"VEO 3 API error: {str(e)}")
    
    def get_generation_status(self, generation_id):
        """Get the status of a video generation request."""
        try:
            response = requests.get(
                f"{self.api_url}/status/{generation_id}",
                headers=self.headers,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"VEO 3 API status error: {str(e)}")


class GCPStorageService:
    """Service for Google Cloud Storage operations."""
    
    def __init__(self):
        self.project_id = settings.GCP_PROJECT_ID
        self.bucket_name = settings.GCP_BUCKET_NAME
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize GCP Storage client."""
        try:
            credentials, project = default()
            self.client = storage.Client(
                project=self.project_id,
                credentials=credentials
            )
        except Exception as e:
            print(f"Warning: Could not initialize GCP Storage client: {e}")
            self.client = None
    
    def upload_file(self, file_path, destination_path):
        """
        Upload a file to GCP Storage bucket.
        
        Args:
            file_path (str): Local file path
            destination_path (str): Destination path in bucket
            
        Returns:
            str: Public URL of uploaded file
        """
        if not self.client:
            raise Exception("GCP Storage client not initialized")
        
        try:
            bucket = self.client.bucket(self.bucket_name)
            blob = bucket.blob(destination_path)
            
            blob.upload_from_filename(file_path)
            blob.make_public()
            
            return blob.public_url
        except Exception as e:
            raise Exception(f"GCP Storage upload error: {str(e)}")
    
    def upload_file_from_memory(self, file_data, destination_path, content_type=None):
        """
        Upload file data from memory to GCP Storage.
        
        Args:
            file_data (bytes): File data
            destination_path (str): Destination path in bucket
            content_type (str): MIME type of the file
            
        Returns:
            str: Public URL of uploaded file
        """
        if not self.client:
            raise Exception("GCP Storage client not initialized")
        
        try:
            bucket = self.client.bucket(self.bucket_name)
            blob = bucket.blob(destination_path)
            
            blob.upload_from_string(file_data, content_type=content_type)
            blob.make_public()
            
            return blob.public_url
        except Exception as e:
            raise Exception(f"GCP Storage upload error: {str(e)}")
    
    def delete_file(self, destination_path):
        """Delete a file from GCP Storage bucket."""
        if not self.client:
            raise Exception("GCP Storage client not initialized")
        
        try:
            bucket = self.client.bucket(self.bucket_name)
            blob = bucket.blob(destination_path)
            blob.delete()
            return True
        except Exception as e:
            raise Exception(f"GCP Storage delete error: {str(e)}")


class VertexAIService:
    """Service for Google Vertex AI operations."""
    
    def __init__(self):
        self.project_id = settings.GCP_PROJECT_ID
        self.location = "us-central1"
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Vertex AI client."""
        try:
            aiplatform.init(project=self.project_id, location=self.location)
        except Exception as e:
            print(f"Warning: Could not initialize Vertex AI client: {e}")
    
    def generate_text_prompt(self, base_prompt, context=None):
        """
        Enhance text prompt using Vertex AI.
        
        Args:
            base_prompt (str): Original prompt
            context (str): Additional context
            
        Returns:
            str: Enhanced prompt
        """
        # This is a placeholder for Vertex AI text generation
        # In a real implementation, you would use Vertex AI's text generation models
        enhanced_prompt = f"""
        Create a cinematic video based on the following prompt:
        
        Original prompt: {base_prompt}
        
        Context: {context or 'No additional context provided'}
        
        Please ensure the video has:
        - High visual quality
        - Smooth transitions
        - Appropriate pacing
        - Cinematic composition
        """
        
        return enhanced_prompt.strip()



