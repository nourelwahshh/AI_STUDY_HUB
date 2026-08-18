from django.conf import settings
from django.db import models


class Resource(models.Model):
    """Learning resource saved by a user (spec section 3.5)."""

    TYPE_ARTICLE = "article"
    TYPE_VIDEO = "video"
    TYPE_BOOK = "book"
    TYPE_COURSE = "course"
    TYPE_TOOL = "tool"
    TYPE_OTHER = "other"

    RESOURCE_TYPE_CHOICES = [
        (TYPE_ARTICLE, "Article"),
        (TYPE_VIDEO, "Video"),
        (TYPE_BOOK, "Book"),
        (TYPE_COURSE, "Course"),
        (TYPE_TOOL, "Tool"),
        (TYPE_OTHER, "Other"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="resources"
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    link = models.URLField(max_length=500)
    resource_type = models.CharField(
        max_length=20, choices=RESOURCE_TYPE_CHOICES, default=TYPE_OTHER
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
