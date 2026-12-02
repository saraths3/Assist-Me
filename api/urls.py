from django.urls import path
from . import views

# TODO (DRF): Wire a DefaultRouter here as you add ModelViewSets in `api/views.py`.
urlpatterns = [
    path("health/", views.health_check, name="api-health"),
]
