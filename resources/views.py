from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404

from core.models import ActivityLog
from .forms import ResourceForm
from .models import Resource


@login_required
def resource_list(request):
    resources = Resource.objects.filter(user=request.user)

    q = request.GET.get("q")
    resource_type = request.GET.get("type")

    if q:
        resources = resources.filter(title__icontains=q) | resources.filter(description__icontains=q)
        resources = resources.distinct()

    if resource_type in dict(Resource.RESOURCE_TYPE_CHOICES):
        resources = resources.filter(resource_type=resource_type)

    paginator = Paginator(resources, 9)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "resources/resource_list.html", {
        "page_obj": page_obj,
        "q": q or "",
        "resource_type": resource_type or "",
        "type_choices": Resource.RESOURCE_TYPE_CHOICES,
    })


@login_required
def resource_create(request):
    if request.method == "POST":
        form = ResourceForm(request.POST)
        if form.is_valid():
            resource = form.save(commit=False)
            resource.user = request.user
            resource.save()
            ActivityLog.log(request.user, "resource_added", f"Added resource '{resource.title}'")
            messages.success(request, "Resource added successfully.")
            return redirect("resources:resource_list")
    else:
        form = ResourceForm()
    return render(request, "resources/resource_form.html", {"form": form, "title": "Add Resource"})


@login_required
def resource_update(request, pk):
    resource = get_object_or_404(Resource, pk=pk, user=request.user)
    if request.method == "POST":
        form = ResourceForm(request.POST, instance=resource)
        if form.is_valid():
            form.save()
            messages.success(request, "Resource updated successfully.")
            return redirect("resources:resource_list")
    else:
        form = ResourceForm(instance=resource)
    return render(request, "resources/resource_form.html", {"form": form, "title": "Edit Resource"})


@login_required
def resource_delete(request, pk):
    resource = get_object_or_404(Resource, pk=pk, user=request.user)
    if request.method == "POST":
        title = resource.title
        resource.delete()
        ActivityLog.log(request.user, "resource_added", f"Deleted resource '{title}'")
        messages.success(request, "Resource deleted.")
        return redirect("resources:resource_list")
    return render(request, "resources/resource_confirm_delete.html", {"resource": resource})


@login_required
def resource_search_api(request):
    """JSON endpoint consumed by JS live search on the resources page."""
    q = request.GET.get("q", "")
    resources = Resource.objects.filter(user=request.user)
    if q:
        resources = resources.filter(title__icontains=q)
    data = [
        {"id": r.id, "title": r.title, "type": r.get_resource_type_display()}
        for r in resources[:20]
    ]
    return JsonResponse({"results": data})
