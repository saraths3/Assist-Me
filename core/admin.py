from django.contrib import admin
from .models import ActivityLog, ApiToken, Note, Task, UserPreference


@admin.register(ApiToken)
class ApiTokenAdmin(admin.ModelAdmin):
    list_display = ("user", "name", "prefix", "is_active", "created_at", "last_used_at")
    list_filter = ("is_active",)
    search_fields = ("user__email", "name", "prefix")


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "priority", "status", "due_date", "created_at")
    list_filter = ("status", "priority")
    search_fields = ("title", "description", "tag", "user__email")


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "tag", "is_pinned", "updated_at")
    list_filter = ("is_pinned", "tag")
    search_fields = ("title", "content", "user__email")


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "level", "source", "user", "message")
    list_filter = ("level", "source")
    search_fields = ("message", "source", "user__email")


@admin.register(UserPreference)
class UserPreferenceAdmin(admin.ModelAdmin):
    list_display = ("user", "default_provider", "stream_responses", "compact_mode", "updated_at")
