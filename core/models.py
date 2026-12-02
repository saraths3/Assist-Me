from django.conf import settings
from django.db import models

UserModel = settings.AUTH_USER_MODEL


class ApiToken(models.Model):
    """
    Assist-Me internal API authentication tokens (hashed).
    Raw tokens are generated via `core.utils.generate_token()` and shown once.
    TODO (DRF): Use this in a custom DRF BaseAuthentication class for API requests.
    """

    user = models.ForeignKey(UserModel, on_delete=models.CASCADE, related_name="api_tokens")
    name = models.CharField(max_length=100, default="Default Token")
    prefix = models.CharField(max_length=16, blank=True, help_text="Short prefix for UI identification.")
    token_hash = models.CharField(max_length=256, unique=True)
    is_active = models.BooleanField(default=True)
    last_used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.email} — {self.name}"


class Task(models.Model):
    """User tasks managed from the Tasks workspace and exposed via DRF later."""

    class Priority(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        COMPLETED = "completed", "Completed"

    user = models.ForeignKey(UserModel, on_delete=models.CASCADE, related_name="tasks")
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    priority = models.CharField(max_length=10, choices=Priority.choices, default=Priority.MEDIUM)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.PENDING)
    tag = models.CharField(max_length=50, blank=True)
    due_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["status", "-created_at"]

    def __str__(self):
        return f"[{self.status}] {self.title}"


class Note(models.Model):
    """Quick markdown/text notes for the user's knowledge base."""

    user = models.ForeignKey(UserModel, on_delete=models.CASCADE, related_name="notes")
    title = models.CharField(max_length=255)
    content = models.TextField(blank=True)
    tag = models.CharField(max_length=50, blank=True)
    is_pinned = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-is_pinned", "-updated_at"]

    def __str__(self):
        return self.title


class ActivityLog(models.Model):
    """Audit & runtime activity events visible in the Logs view."""

    class Level(models.TextChoices):
        INFO = "INFO", "Info"
        WARNING = "WARNING", "Warning"
        ERROR = "ERROR", "Error"

    user = models.ForeignKey(
        UserModel, on_delete=models.CASCADE, null=True, blank=True, related_name="activity_logs"
    )
    level = models.CharField(max_length=10, choices=Level.choices, default=Level.INFO)
    source = models.CharField(max_length=50, default="core")
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.level}] {self.source}: {self.message[:50]}"


class UserPreference(models.Model):
    """Per-user workspace and assistant defaults."""

    user = models.OneToOneField(UserModel, on_delete=models.CASCADE, related_name="preference")
    default_provider = models.CharField(max_length=30, default="gemini")
    stream_responses = models.BooleanField(default=True)
    compact_mode = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Preferences ({self.user.email})"
