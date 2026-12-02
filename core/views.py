from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from assistant.models import AIProviderKey, Conversation, Message
from .models import ActivityLog, ApiToken, Note, Task, UserPreference
from .utils import generate_token


def _log_event(user, level: str, source: str, message: str) -> None:
    """Helper to record an ActivityLog entry for the user."""
    ActivityLog.objects.create(user=user, level=level, source=source, message=message)


def home_view(request):
    """Public landing page."""
    return render(request, "core/landing.html")


@login_required
def dashboard_view(request):
    """Main authenticated workspace overview."""
    user = request.user
    tasks_qs = Task.objects.filter(user=user)
    notes_qs = Note.objects.filter(user=user)
    logs_qs = ActivityLog.objects.filter(user=user)

    context = {
        "pending_tasks": tasks_qs.filter(status=Task.Status.PENDING)[:4],
        "pending_count": tasks_qs.filter(status=Task.Status.PENDING).count(),
        "completed_count": tasks_qs.filter(status=Task.Status.COMPLETED).count(),
        "recent_notes": notes_qs[:3],
        "notes_count": notes_qs.count(),
        "recent_logs": logs_qs[:4],
        "active_keys_count": AIProviderKey.objects.filter(user=user, is_active=True).count(),
        "tokens_count": ApiToken.objects.filter(user=user, is_active=True).count(),
        "last_conversation": Conversation.objects.filter(user=user).first(),
    }
    return render(request, "core/home.html", context)


@login_required
def tasks_view(request):
    """Task list, creation, completion toggle, and deletion."""
    user = request.user

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "create":
            title = request.POST.get("title", "").strip()
            priority = request.POST.get("priority", Task.Priority.MEDIUM)
            tag = request.POST.get("tag", "").strip()
            due_date = request.POST.get("due_date") or None
            if title:
                Task.objects.create(
                    user=user,
                    title=title,
                    priority=priority,
                    tag=tag,
                    due_date=due_date,
                )
                _log_event(user, ActivityLog.Level.INFO, "tasks", f"Created task: {title}")
                messages.success(request, "Task added.")
            return redirect("tasks")

        if action == "toggle":
            task = get_object_or_404(Task, pk=request.POST.get("task_id"), user=user)
            task.status = (
                Task.Status.COMPLETED
                if task.status == Task.Status.PENDING
                else Task.Status.PENDING
            )
            task.save(update_fields=["status", "updated_at"])
            return redirect(request.get_full_path())

        if action == "delete":
            task = get_object_or_404(Task, pk=request.POST.get("task_id"), user=user)
            title = task.title
            task.delete()
            _log_event(user, ActivityLog.Level.INFO, "tasks", f"Deleted task: {title}")
            messages.info(request, "Task deleted.")
            return redirect("tasks")

    active_filter = request.GET.get("filter", "all")
    all_tasks = Task.objects.filter(user=user)

    if active_filter == "pending":
        tasks = all_tasks.filter(status=Task.Status.PENDING)
    elif active_filter == "completed":
        tasks = all_tasks.filter(status=Task.Status.COMPLETED)
    elif active_filter == "high":
        tasks = all_tasks.filter(priority=Task.Priority.HIGH, status=Task.Status.PENDING)
    else:
        tasks = all_tasks

    context = {
        "tasks": tasks,
        "active_filter": active_filter,
        "all_count": all_tasks.count(),
        "pending_count": all_tasks.filter(status=Task.Status.PENDING).count(),
        "completed_count": all_tasks.filter(status=Task.Status.COMPLETED).count(),
        "high_count": all_tasks.filter(
            priority=Task.Priority.HIGH, status=Task.Status.PENDING
        ).count(),
    }
    return render(request, "core/tasks.html", context)


@login_required
def assistant_view(request):
    """AI Assistant chat threads and message history."""
    user = request.user
    provider_keys = AIProviderKey.objects.filter(user=user, is_active=True)

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "new_chat":
            pref = UserPreference.objects.filter(user=user).first()
            provider = pref.default_provider if pref else "gemini"
            conv = Conversation.objects.create(user=user, title="New Chat", provider=provider)
            return redirect(f"/assistant/?chat={conv.id}")

        if action == "delete_chat":
            conv = get_object_or_404(Conversation, pk=request.POST.get("chat_id"), user=user)
            conv.delete()
            messages.info(request, "Conversation removed.")
            return redirect("assistant")

        if action == "send_message":
            prompt = request.POST.get("prompt", "").strip()
            chat_id = request.POST.get("chat_id")
            provider = request.POST.get("provider", "gemini")

            if chat_id:
                conv = get_object_or_404(Conversation, pk=chat_id, user=user)
            else:
                conv = Conversation.objects.create(
                    user=user,
                    title=prompt[:45] if prompt else "New Chat",
                    provider=provider,
                )

            if prompt:
                if conv.title == "New Chat" and not conv.messages.exists():
                    conv.title = prompt[:45]
                    conv.provider = provider
                    conv.save(update_fields=["title", "provider", "updated_at"])

                Message.objects.create(conversation=conv, role=Message.Role.USER, content=prompt)

                # TODO: Replace this placeholder with a real provider SDK call or DRF endpoint
                # using `AIProviderKey.objects.filter(user=user, provider=provider, is_active=True).first()`.
                active_key = provider_keys.filter(provider=provider).first()
                if active_key:
                    reply = (
                        f"[{active_key.get_provider_display()} ready — key '{active_key.label}']\n"
                        f"Received prompt: \"{prompt}\"\n\n"
                        "Connect your REST/LLM client in `core/views.py` or `api/views.py` to stream live responses."
                    )
                else:
                    reply = (
                        f"No active API key found for provider '{provider}'. "
                        "Add your API key in Settings -> External AI Provider Keys to enable live replies."
                    )

                Message.objects.create(
                    conversation=conv, role=Message.Role.ASSISTANT, content=reply
                )
                _log_event(user, ActivityLog.Level.INFO, "assistant", f"Prompt sent ({provider})")

            return redirect(f"/assistant/?chat={conv.id}")

    conversations = Conversation.objects.filter(user=user)
    chat_id = request.GET.get("chat")
    if chat_id:
        active_chat = get_object_or_404(Conversation, pk=chat_id, user=user)
    else:
        active_chat = conversations.first()

    chat_messages = active_chat.messages.all() if active_chat else []

    context = {
        "conversations": conversations,
        "active_chat": active_chat,
        "chat_messages": chat_messages,
        "provider_keys": provider_keys,
        "providers": AIProviderKey.Provider.choices,
    }
    return render(request, "core/assistant.html", context)


@login_required
def notes_view(request):
    """Split-pane notes manager (list, search, create, edit, delete)."""
    user = request.user

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "create":
            note = Note.objects.create(
                user=user,
                title="Untitled Note",
                content="",
                tag="general",
            )
            _log_event(user, ActivityLog.Level.INFO, "notes", "Created new note")
            return redirect(f"/notes/?note={note.id}")

        if action == "save":
            note = get_object_or_404(Note, pk=request.POST.get("note_id"), user=user)
            note.title = request.POST.get("title", "").strip() or "Untitled Note"
            note.content = request.POST.get("content", "")
            note.tag = request.POST.get("tag", "").strip()
            note.is_pinned = request.POST.get("is_pinned") == "on"
            note.save()
            messages.success(request, "Note saved.")
            return redirect(f"/notes/?note={note.id}")

        if action == "delete":
            note = get_object_or_404(Note, pk=request.POST.get("note_id"), user=user)
            note.delete()
            messages.info(request, "Note deleted.")
            return redirect("notes")

    query = request.GET.get("q", "").strip()
    notes = Note.objects.filter(user=user)
    if query:
        notes = notes.filter(
            Q(title__icontains=query) | Q(content__icontains=query) | Q(tag__icontains=query)
        )

    note_id = request.GET.get("note")
    if note_id:
        active_note = get_object_or_404(Note, pk=note_id, user=user)
    else:
        active_note = notes.first()

    context = {
        "notes": notes,
        "active_note": active_note,
        "query": query,
    }
    return render(request, "core/notes.html", context)


@login_required
def logs_view(request):
    """Activity & system event log viewer."""
    user = request.user

    if request.method == "POST" and request.POST.get("action") == "clear":
        ActivityLog.objects.filter(user=user).delete()
        messages.info(request, "Activity logs cleared.")
        return redirect("logs")

    level = request.GET.get("level", "ALL")
    query = request.GET.get("q", "").strip()

    all_logs = ActivityLog.objects.filter(user=user)
    logs = all_logs
    if level != "ALL":
        logs = logs.filter(level=level)
    if query:
        logs = logs.filter(Q(message__icontains=query) | Q(source__icontains=query))

    context = {
        "logs": logs[:100],
        "active_level": level,
        "query": query,
        "all_count": all_logs.count(),
        "info_count": all_logs.filter(level=ActivityLog.Level.INFO).count(),
        "warning_count": all_logs.filter(level=ActivityLog.Level.WARNING).count(),
        "error_count": all_logs.filter(level=ActivityLog.Level.ERROR).count(),
    }
    return render(request, "core/logs.html", context)


@login_required
def settings_view(request):
    """Profile, external AI provider API keys, internal API tokens, and preferences."""
    user = request.user
    pref, _ = UserPreference.objects.get_or_create(user=user)

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "update_profile":
            user.first_name = request.POST.get("first_name", "").strip()
            user.last_name = request.POST.get("last_name", "").strip()
            user.save(update_fields=["first_name", "last_name"])
            messages.success(request, "Profile updated.")
            return redirect("settings")

        if action == "add_provider_key":
            provider = request.POST.get("provider", AIProviderKey.Provider.GEMINI)
            label = request.POST.get("label", "").strip() or f"{provider.title()} Key"
            api_key = request.POST.get("api_key", "").strip()
            model_name = request.POST.get("model_name", "").strip()

            if api_key:
                AIProviderKey.objects.create(
                    user=user,
                    provider=provider,
                    label=label,
                    api_key=api_key,
                    model_name=model_name,
                )
                _log_event(
                    user,
                    ActivityLog.Level.INFO,
                    "settings",
                    f"Added {provider} API key ({label})",
                )
                messages.success(request, f"Saved {provider.title()} API key.")
            else:
                messages.error(request, "API key value cannot be empty.")
            return redirect("settings")

        if action == "toggle_provider_key":
            key_obj = get_object_or_404(AIProviderKey, pk=request.POST.get("key_id"), user=user)
            key_obj.is_active = not key_obj.is_active
            key_obj.save(update_fields=["is_active", "updated_at"])
            return redirect("settings")

        if action == "delete_provider_key":
            key_obj = get_object_or_404(AIProviderKey, pk=request.POST.get("key_id"), user=user)
            key_obj.delete()
            _log_event(user, ActivityLog.Level.WARNING, "settings", "Removed external API key")
            messages.info(request, "API key deleted.")
            return redirect("settings")

        if action == "generate_api_token":
            name = request.POST.get("token_name", "").strip() or "Personal Token"
            raw_token, token_hash, prefix = generate_token()
            ApiToken.objects.create(
                user=user,
                name=name,
                prefix=prefix,
                token_hash=token_hash,
            )
            request.session["new_raw_token"] = raw_token
            _log_event(user, ActivityLog.Level.INFO, "settings", f"Generated API token: {name}")
            messages.success(request, "New Assist-Me API token generated. Copy it now!")
            return redirect("settings")

        if action == "revoke_api_token":
            token = get_object_or_404(ApiToken, pk=request.POST.get("token_id"), user=user)
            token.delete()
            _log_event(user, ActivityLog.Level.WARNING, "settings", "Revoked API token")
            messages.info(request, "API token revoked.")
            return redirect("settings")

        if action == "update_preferences":
            pref.default_provider = request.POST.get("default_provider", "gemini")
            pref.stream_responses = request.POST.get("stream_responses") == "on"
            pref.compact_mode = request.POST.get("compact_mode") == "on"
            pref.save()
            messages.success(request, "Preferences saved.")
            return redirect("settings")

    new_raw_token = request.session.pop("new_raw_token", None)

    context = {
        "pref": pref,
        "provider_keys": AIProviderKey.objects.filter(user=user),
        "api_tokens": ApiToken.objects.filter(user=user),
        "providers": AIProviderKey.Provider.choices,
        "new_raw_token": new_raw_token,
        "social_accounts": user.socialaccount_set.all(),
    }
    return render(request, "core/settings.html", context)
