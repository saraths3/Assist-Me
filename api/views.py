from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

# ==============================================================================
# API App — Reserved for your Django REST Framework Endpoints
# ==============================================================================
# Next Steps for DRF:
# 1. Build a custom DRF authentication class using `core.models.ApiToken` and
#    `core.utils.hash_token` (check Authorization: Bearer ast_...).
# 2. Add ViewSets / APIViews in this file using the serializers in `api/serializers.py`:
#    - TaskViewSet (GET/POST/PATCH/DELETE /api/tasks/)
#    - NoteViewSet (GET/POST/PATCH/DELETE /api/notes/)
#    - AIProviderKeyViewSet (GET/POST/DELETE /api/keys/)
#    - ConversationViewSet + chat completion endpoint (/api/assistant/chat/)
# 3. Register them with a DRF `DefaultRouter` in `api/urls.py`.
# ==============================================================================


@api_view(["GET"])
@permission_classes([AllowAny])
def health_check(request):
    """Simple DRF health check endpoint at /api/health/."""
    return Response({"status": "ok", "service": "assist-me-api"})
