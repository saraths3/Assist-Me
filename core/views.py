from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required

def home_view(request):
    """Renders the landing/home page."""
    return render(request, "home.html")


@login_required
def dashboard_view(request):
    """Renders the main core dashboard."""
    return render(request, "core/home.html")


@login_required
def tasks_view(request):
    """Renders the tasks management page."""
    return render(request, "tasks.html")


@login_required
def assistant_view(request):
    """Renders the assistant / CLI chat interface."""
    return render(request, "assistant.html")


@login_required
def notes_view(request):
    """Renders the notes page."""
    return render(request, "notes.html")


@login_required
def logs_view(request):
    """Renders the system logs page."""
    return render(request, "logs.html")


@login_required
def settings_view(request):
    """Renders the user/app settings page."""
    return render(request, "settings.html")
