from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from core.models import ActivityLog
from notes.models import Note
from .models import NoteSummary, ChatConversation, ChatMessage
from .services import summarize_text, chat_reply, AIServiceError


@login_required
def ai_home(request):
    """Hub page linking to the two AI features."""
    notes_with_summary = NoteSummary.objects.filter(note__user=request.user).count()
    conversations = ChatConversation.objects.filter(user=request.user)[:5]
    return render(request, "ai_assistant/home.html", {
        "notes_with_summary": notes_with_summary,
        "conversations": conversations,
    })


@login_required
def summarize_list(request):
    """Lists the user's notes so they can generate/view an AI summary for each."""
    notes = (
        Note.objects.filter(user=request.user)
        .select_related("category", "ai_summary")
        .order_by("-updated_at")
    )
    return render(request, "ai_assistant/summarize_list.html", {"notes": notes})


@login_required
def summarize_note(request, pk):
    """Generates (or regenerates) an AI summary for a single note."""
    note = get_object_or_404(Note, pk=pk, user=request.user)

    if request.method == "POST":
        if not note.content.strip():
            messages.warning(request, "This note has no content to summarize.")
            return redirect("ai_assistant:summarize_list")
        try:
            summary_text = summarize_text(note.content)
        except AIServiceError as exc:
            messages.error(request, str(exc))
            return redirect("ai_assistant:summarize_list")

        NoteSummary.objects.update_or_create(
            note=note,
            defaults={"summary_text": summary_text, "model_used": "gemini"},
        )
        ActivityLog.log(request.user, "ai_used", f"Summarized note '{note.title}' with AI")
        messages.success(request, "Summary generated successfully.")

    return redirect("ai_assistant:summarize_list")


@login_required
def chat_list(request):
    conversations = ChatConversation.objects.filter(user=request.user)
    return render(request, "ai_assistant/chat_list.html", {"conversations": conversations})


@login_required
def chat_new(request):
    conversation = ChatConversation.objects.create(user=request.user)
    return redirect("ai_assistant:chat_detail", pk=conversation.pk)


@login_required
def chat_detail(request, pk):
    conversation = get_object_or_404(ChatConversation, pk=pk, user=request.user)

    if request.method == "POST":
        user_text = request.POST.get("message", "").strip()
        if user_text:
            history = list(conversation.messages.all())
            ChatMessage.objects.create(conversation=conversation, role=ChatMessage.ROLE_USER, content=user_text)

            if conversation.messages.count() == 1:
                conversation.title = user_text[:60]

            try:
                reply_text = chat_reply(history, user_text)
                ChatMessage.objects.create(
                    conversation=conversation, role=ChatMessage.ROLE_ASSISTANT, content=reply_text
                )
                ActivityLog.log(request.user, "ai_used", "Chatted with the AI Study Assistant")
            except AIServiceError as exc:
                messages.error(request, str(exc))

            conversation.save()
        return redirect("ai_assistant:chat_detail", pk=conversation.pk)

    return render(request, "ai_assistant/chat_detail.html", {
        "conversation": conversation,
        "chat_messages": conversation.messages.all(),
    })


@login_required
def chat_delete(request, pk):
    conversation = get_object_or_404(ChatConversation, pk=pk, user=request.user)
    if request.method == "POST":
        conversation.delete()
        messages.success(request, "Conversation deleted.")
        return redirect("ai_assistant:chat_list")
    return render(request, "ai_assistant/chat_confirm_delete.html", {"conversation": conversation})
