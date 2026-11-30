from core import views
from django.urls import path

urlpatterns = [
    path("", views.home_view, name="landing"),
    path("dashboard/", views.dashboard_view, name="home"),
    path("tasks/", views.tasks_view, name="tasks"),
    path("assistant/", views.assistant_view, name="assistant"),
    path("notes/", views.notes_view, name="notes"),
    path("logs/", views.logs_view, name="logs"),
    path("settings/", views.settings_view, name="settings"),
]