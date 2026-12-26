from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import ChatMessage, ChatSession
from .services import ask_documents


@login_required
def chat_workspace_view(request, session_id=None):
    sessions = ChatSession.objects.filter(user=request.user)
    active_session = None
    messages = []

    if session_id is not None:
        active_session = get_object_or_404(ChatSession, pk=session_id, user=request.user)
        messages = active_session.messages.all()
    elif sessions.exists():
        active_session = sessions.first()
        messages = active_session.messages.all()

    return render(
        request,
        "chat/workspace.html",
        {
            "sessions": sessions,
            "active_session": active_session,
            "messages": messages,
        },
    )


@login_required
@require_POST
def create_session_view(request):
    session = ChatSession.objects.create(user=request.user, title="New Chat")
    return redirect("chat_session", session_id=session.pk)


@login_required
@require_POST
def send_message_view(request, session_id):
    session = get_object_or_404(ChatSession, pk=session_id, user=request.user)
    prompt = request.POST.get("message", "").strip()
    result = ask_documents(request.user, prompt)

    if prompt:
        ChatMessage.objects.create(
            session=session,
            role=ChatMessage.Role.ASSISTANT,
            content=result.get("answer", ""),
            sources=result.get("sources", []),
        )

        if session.title == "New Chat":
            session.title = prompt[:45]
            session.save(update_fields=["title"])

        # Placeholder response until ai_engine is connected
        ChatMessage.objects.create(
            session=session,
            role=ChatMessage.Role.ASSISTANT,
            content="AI engine is not connected yet. Once Member 1 shares the RAG function, answers with PDF citations will appear here.",
            sources=[],
        )

    return redirect("chat_session", session_id=session.pk)


@login_required
@require_POST
def delete_session_view(request, session_id):
    session = get_object_or_404(ChatSession, pk=session_id, user=request.user)
    session.delete()
    return redirect("chat_workspace")