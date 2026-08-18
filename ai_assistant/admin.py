from django.contrib import admin
from .models import NoteSummary, ChatConversation, ChatMessage


@admin.register(NoteSummary)
class NoteSummaryAdmin(admin.ModelAdmin):
    list_display = ("note", "model_used", "updated_at")


class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    extra = 0


@admin.register(ChatConversation)
class ChatConversationAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "updated_at")
    inlines = [ChatMessageInline]
