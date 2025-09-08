from django.shortcuts import render


def dashboard(request):
    """Main dashboard view with video creation and tutorials sections."""
    
    # Sample tutorial data - in production, this would come from a database
    tutorials = [
        {
            'title': 'Getting Started with VEO 3',
            'description': 'Learn the basics of creating videos with VEO 3 API',
            'youtube_url': 'https://www.youtube.com/watch?v=example1',
            'thumbnail': 'https://img.youtube.com/vi/example1/maxresdefault.jpg'
        },
        {
            'title': 'Advanced Video Creation Techniques',
            'description': 'Master advanced features and techniques',
            'youtube_url': 'https://www.youtube.com/watch?v=example2',
            'thumbnail': 'https://img.youtube.com/vi/example2/maxresdefault.jpg'
        },
        {
            'title': 'AI Prompt Engineering for Videos',
            'description': 'Learn how to write effective prompts for video generation',
            'youtube_url': 'https://www.youtube.com/watch?v=example3',
            'thumbnail': 'https://img.youtube.com/vi/example3/maxresdefault.jpg'
        },
        {
            'title': 'Troubleshooting Common Issues',
            'description': 'Solutions to common problems in video creation',
            'youtube_url': 'https://www.youtube.com/watch?v=example4',
            'thumbnail': 'https://img.youtube.com/vi/example4/maxresdefault.jpg'
        }
    ]
    
    context = {
        'tutorials': tutorials,
    }
    
    return render(request, 'dashboard/dashboard.html', context)


