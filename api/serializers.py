from rest_framework import serializers
from assistant.models import AIProviderKey, Conversation, Message
from core.models import ActivityLog, Note, Task

# TODO (DRF): Customize fields, validation, and create/update behavior here.


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ["id", "title", "description", "priority", "status", "tag", "due_date", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class NoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Note
        fields = ["id", "title", "content", "tag", "is_pinned", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class ActivityLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActivityLog
        fields = ["id", "level", "source", "message", "created_at"]
        read_only_fields = ["id", "created_at"]


class AIProviderKeySerializer(serializers.ModelSerializer):
    masked_key = serializers.CharField(read_only=True)

    class Meta:
        model = AIProviderKey
        fields = ["id", "provider", "label", "api_key", "masked_key", "model_name", "is_active", "created_at"]
        extra_kwargs = {"api_key": {"write_only": True}}


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ["id", "role", "content", "created_at"]


class ConversationSerializer(serializers.ModelSerializer):
    messages = MessageSerializer(many=True, read_only=True)

    class Meta:
        model = Conversation
        fields = ["id", "title", "provider", "model_name", "messages", "created_at", "updated_at"]
