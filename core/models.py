from django.conf import settings
from django.db import models


class ActivityLog(models.Model):
    """Generic activity log shared across apps (task, note, resource, ai, etc.)."""

    ACTION_CHOICES = [
        ("task_created", "Task Created"),
        ("task_completed", "Task Completed"),
        ("task_updated", "Task Updated"),
        ("task_deleted", "Task Deleted"),
        ("note_created", "Note Created"),
        ("note_updated", "Note Updated"),
        ("note_deleted", "Note Deleted"),
        ("note_exported", "Note Exported as PDF"),
        ("resource_added", "Resource Added"),
        ("ai_used", "AI Feature Used"),
        ("profile_updated", "Profile Updated"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="activities")
    action = models.CharField(max_length=30, choices=ACTION_CHOICES)
    description = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} - {self.get_action_display()}"

    @classmethod
    def log(cls, user, action, description):
        return cls.objects.create(user=user, action=action, description=description)
