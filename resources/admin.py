from django.contrib import admin
from .models import Resource


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "resource_type", "created_at")
    list_filter = ("resource_type", "created_at")
    search_fields = ("title", "description", "link")
