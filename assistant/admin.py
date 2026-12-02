from django.contrib import admin
from .models import AIProviderKey, Conversation, Message


@admin.register(AIProviderKey)
class AIProviderKeyAdmin(admin.ModelAdmin):
    list_display = ("label", "user", "provider", "model_name", "is_active", "updated_at")
    list_filter = ("provider", "is_active")
    search_fields = ("label", "user__email", "model_name")


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "provider", "model_name", "updated_at")
    list_filter = ("provider",)
    search_fields = ("title", "user__email")


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("conversation", "role", "created_at")
    list_filter = ("role",)
    search_fields = ("content",)
