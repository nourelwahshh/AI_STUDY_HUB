from django.apps import apps
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone

from core.models import ActivityLog
from notes.models import Note
from planner.models import Task


def _resources_count(user):
    """Safely count resources even before Person 2's app exists."""
    if apps.is_installed("resources"):
        Resource = apps.get_model("resources", "Resource")
        return Resource.objects.filter(user=user).count()
    return 0


def dashboard_home(request):
    # Guest user → Home/Landing Page
    if not request.user.is_authenticated:
        return render(request, "home/landing.html")

    # Logged-in user → Dashboard
    user = request.user

    total_tasks = Task.objects.filter(user=user).count()
    pending_tasks = Task.objects.filter(
        user=user,
        is_completed=False
    ).count()

    completed_tasks = Task.objects.filter(
        user=user,
        is_completed=True
    ).count()

    total_notes = Note.objects.filter(user=user).count()
    total_resources = _resources_count(user)

    recent_activity = ActivityLog.objects.filter(
        user=user
    )[:8]

    upcoming_tasks = Task.objects.filter(
        user=user,
        is_completed=False,
        due_date__gte=timezone.localdate()
    ).order_by("due_date")[:5]

    context = {
        "total_tasks": total_tasks,
        "pending_tasks": pending_tasks,
        "completed_tasks": completed_tasks,
        "total_notes": total_notes,
        "total_resources": total_resources,
        "recent_activity": recent_activity,
        "upcoming_tasks": upcoming_tasks,
    }

    return render(
        request,
        "dashboard/home.html",
        context
    )


@login_required
def chart_data_api(request):
    """Feeds the Chart.js widgets on the dashboard."""

    user = request.user

    data = {
        "tasks": {
            "completed": Task.objects.filter(
                user=user,
                is_completed=True
            ).count(),

            "pending": Task.objects.filter(
                user=user,
                is_completed=False
            ).count(),
        },

        "priority": {
            "low": Task.objects.filter(
                user=user,
                priority="low"
            ).count(),

            "medium": Task.objects.filter(
                user=user,
                priority="medium"
            ).count(),

            "high": Task.objects.filter(
                user=user,
                priority="high"
            ).count(),
        },
    }

    return JsonResponse(data)