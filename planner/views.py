from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404

from core.models import ActivityLog
from .forms import TaskForm
from .models import Task


@login_required
def task_list(request):
    tasks = Task.objects.filter(user=request.user)

    status = request.GET.get("status")
    priority = request.GET.get("priority")
    q = request.GET.get("q")

    if status == "completed":
        tasks = tasks.filter(is_completed=True)
    elif status == "pending":
        tasks = tasks.filter(is_completed=False)

    if priority in dict(Task.PRIORITY_CHOICES):
        tasks = tasks.filter(priority=priority)

    if q:
        tasks = tasks.filter(title__icontains=q)

    paginator = Paginator(tasks, 8)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "planner/task_list.html", {
        "page_obj": page_obj,
        "status": status,
        "priority": priority,
        "q": q or "",
    })


@login_required
def task_create(request):
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            ActivityLog.log(request.user, "task_created", f"Created task '{task.title}'")
            messages.success(request, "Task added successfully.")
            return redirect("planner:task_list")
    else:
        form = TaskForm()
    return render(request, "planner/task_form.html", {"form": form, "title": "Add Task"})


@login_required
def task_update(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            ActivityLog.log(request.user, "task_updated", f"Updated task '{task.title}'")
            messages.success(request, "Task updated successfully.")
            return redirect("planner:task_list")
    else:
        form = TaskForm(instance=task)
    return render(request, "planner/task_form.html", {"form": form, "title": "Edit Task"})


@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == "POST":
        title = task.title
        task.delete()
        ActivityLog.log(request.user, "task_deleted", f"Deleted task '{title}'")
        messages.success(request, "Task deleted.")
        return redirect("planner:task_list")
    return render(request, "planner/task_confirm_delete.html", {"task": task})


@login_required
def task_toggle_complete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.is_completed = not task.is_completed
    task.save()
    if task.is_completed:
        ActivityLog.log(request.user, "task_completed", f"Completed task '{task.title}'")
    return redirect("planner:task_list")
