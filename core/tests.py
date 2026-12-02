from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from assistant.models import AIProviderKey, Conversation
from core.models import ActivityLog, ApiToken, Note, Task

User = get_user_model()


class WorkspaceFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="tester@assist.me",
            password="StrongPassword123!",
            first_name="Test",
            last_name="User",
        )

    def test_public_pages_render(self):
        for name in ("landing", "login", "register", "logout", "api-health"):
            res = self.client.get(reverse(name))
            self.assertEqual(res.status_code, 200, f"Failed GET for {name}")

    def test_authenticated_workspace_pages_and_crud(self):
        self.client.force_login(self.user)

        # Dashboard
        res = self.client.get(reverse("home"))
        self.assertEqual(res.status_code, 200)

        # Tasks create, toggle, delete
        self.client.post(reverse("tasks"), {"action": "create", "title": "Verify UI", "priority": "high"})
        task = Task.objects.get(user=self.user)
        self.assertEqual(task.status, Task.Status.PENDING)

        self.client.post(reverse("tasks"), {"action": "toggle", "task_id": task.id})
        task.refresh_from_db()
        self.assertEqual(task.status, Task.Status.COMPLETED)

        self.client.post(reverse("tasks"), {"action": "delete", "task_id": task.id})
        self.assertFalse(Task.objects.filter(id=task.id).exists())

        # Settings: AIProviderKey & ApiToken
        self.client.post(
            reverse("settings"),
            {
                "action": "add_provider_key",
                "provider": "gemini",
                "label": "My Gemini",
                "api_key": "AIzaSyTestKey12345",
                "model_name": "gemini-2.5-flash",
            },
        )
        key = AIProviderKey.objects.get(user=self.user)
        self.assertEqual(key.api_key, "AIzaSyTestKey12345")

        self.client.post(reverse("settings"), {"action": "generate_api_token", "token_name": "CLI"})
        self.assertEqual(ApiToken.objects.filter(user=self.user).count(), 1)

        # Assistant chat
        self.client.post(
            reverse("assistant"),
            {"action": "send_message", "provider": "gemini", "prompt": "Hello Assist-Me"},
        )
        conv = Conversation.objects.get(user=self.user)
        self.assertEqual(conv.messages.count(), 2)

        # Notes create & save
        self.client.post(reverse("notes"), {"action": "create"})
        note = Note.objects.get(user=self.user)
        self.client.post(
            reverse("notes"),
            {"action": "save", "note_id": note.id, "title": "Updated", "content": "Hello", "tag": "dev"},
        )
        note.refresh_from_db()
        self.assertEqual(note.title, "Updated")

        # Logs populated and renders cleanly
        self.assertTrue(ActivityLog.objects.filter(user=self.user).exists())
        res = self.client.get(reverse("logs"))
        self.assertEqual(res.status_code, 200)
