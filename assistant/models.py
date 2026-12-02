from django.conf import settings
from django.db import models

UserModel = settings.AUTH_USER_MODEL


class AIProviderKey(models.Model):
    """
    Stores external LLM/AI provider API keys per user.
    NOTE: Stored in plain text by design for now; add field encryption here later.
    """

    class Provider(models.TextChoices):
        GEMINI = "gemini", "Google Gemini"
        OPENAI = "openai", "OpenAI"
        ANTHROPIC = "anthropic", "Anthropic"
        GROQ = "groq", "Groq"
        OPENROUTER = "openrouter", "OpenRouter"
        CUSTOM = "custom", "Custom Endpoint"

    user = models.ForeignKey(UserModel, on_delete=models.CASCADE, related_name="provider_keys")
    provider = models.CharField(max_length=30, choices=Provider.choices, default=Provider.GEMINI)
    label = models.CharField(max_length=100, help_text="Friendly label, e.g. Personal Gemini Key")
    # TODO: Encrypt `api_key` before saving when ready for production hardening.
    api_key = models.CharField(max_length=512)
    model_name = models.CharField(max_length=100, blank=True, help_text="e.g. gemini-2.5-flash, gpt-4o")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-is_active", "-updated_at"]

    def masked_key(self) -> str:
        """Return a masked representation for safe UI display."""
        if len(self.api_key) <= 8:
            return "••••••••"
        return f"{self.api_key[:4]}••••••••{self.api_key[-4:]}"

    def __str__(self):
        return f"{self.user.email} — {self.get_provider_display()} ({self.label})"


class Conversation(models.Model):
    """A chat thread between the user and the AI assistant."""

    user = models.ForeignKey(UserModel, on_delete=models.CASCADE, related_name="conversations")
    title = models.CharField(max_length=200, default="New Chat")
    provider = models.CharField(max_length=30, default="gemini")
    model_name = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.title} ({self.user.email})"


class Message(models.Model):
    """Individual message inside a Conversation."""

    class Role(models.TextChoices):
        USER = "user", "User"
        ASSISTANT = "assistant", "Assistant"
        SYSTEM = "system", "System"

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages")
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.USER)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"[{self.role}] {self.content[:40]}"
