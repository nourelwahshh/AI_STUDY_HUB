from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.enums import TA_LEFT

from core.models import ActivityLog
from .forms import NoteForm, CategoryForm
from .models import Note, Category


@login_required
def note_list(request):
    notes = Note.objects.filter(user=request.user).select_related("category").prefetch_related("tags")

    q = request.GET.get("q")
    category_id = request.GET.get("category")

    if q:
        notes = notes.filter(title__icontains=q) | notes.filter(content__icontains=q)
        notes = notes.distinct()

    if category_id:
        notes = notes.filter(category_id=category_id)

    paginator = Paginator(notes, 9)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "notes/note_list.html", {
        "page_obj": page_obj,
        "categories": Category.objects.filter(user=request.user),
        "q": q or "",
        "category_id": category_id or "",
    })


@login_required
def note_detail(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    return render(request, "notes/note_detail.html", {"note": note})


@login_required
def note_export_pdf(request, pk):
    """Export a single note as a nicely formatted PDF file."""
    note = get_object_or_404(Note, pk=pk, user=request.user)

    response = HttpResponse(content_type="application/pdf")
    safe_title = "".join(c for c in note.title if c.isalnum() or c in (" ", "_", "-")).strip() or "note"
    response["Content-Disposition"] = f'attachment; filename="{safe_title}.pdf"'

    doc = SimpleDocTemplate(
        response,
        pagesize=A4,
        topMargin=2.5 * cm,
        bottomMargin=2.5 * cm,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        title=note.title,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "NoteTitle", parent=styles["Title"], fontSize=20, textColor=colors.HexColor("#1a1a2e"),
        spaceAfter=6, alignment=TA_LEFT,
    )
    meta_style = ParagraphStyle(
        "NoteMeta", parent=styles["Normal"], fontSize=9, textColor=colors.HexColor("#666666"),
        spaceAfter=14,
    )
    body_style = ParagraphStyle(
        "NoteBody", parent=styles["Normal"], fontSize=11.5, leading=17,
        textColor=colors.HexColor("#222222"),
    )
    footer_style = ParagraphStyle(
        "NoteFooter", parent=styles["Normal"], fontSize=8, textColor=colors.HexColor("#999999"),
    )

    elements = []

    # Title
    elements.append(Paragraph(note.title, title_style))

    # Meta line: category + dates
    category_name = note.category.name if note.category else "Uncategorized"
    meta_parts = [
        f"<b>Category:</b> {category_name}",
        f"<b>Created:</b> {timezone.localtime(note.created_at).strftime('%B %d, %Y at %I:%M %p')}",
    ]
    if note.updated_at and note.updated_at != note.created_at:
        meta_parts.append(f"<b>Updated:</b> {timezone.localtime(note.updated_at).strftime('%B %d, %Y at %I:%M %p')}")
    elements.append(Paragraph(" &nbsp;|&nbsp; ".join(meta_parts), meta_style))

    # Divider
    divider = Table([[""]], colWidths=[17 * cm], rowHeights=[0.5])
    divider.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 1, colors.HexColor("#dddddd"))]))
    elements.append(divider)
    elements.append(Spacer(1, 14))

    # Content (preserve line breaks, escape HTML-sensitive chars)
    content_escaped = (
        note.content.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    )
    for paragraph_text in content_escaped.split("\n"):
        if paragraph_text.strip():
            elements.append(Paragraph(paragraph_text, body_style))
        else:
            elements.append(Spacer(1, 8))
        elements.append(Spacer(1, 4))

    elements.append(Spacer(1, 24))
    elements.append(Paragraph(
        f"Exported from AI Study Hub on {timezone.localtime(timezone.now()).strftime('%B %d, %Y')}",
        footer_style,
    ))

    doc.build(elements)

    ActivityLog.log(request.user, "note_exported", f"Exported note '{note.title}' as PDF")
    return response


@login_required
def note_create(request):
    if request.method == "POST":
        form = NoteForm(request.POST, user=request.user)
        if form.is_valid():
            note = form.save(commit=False)
            note.user = request.user
            note.save()
            form.save_tags(note)
            ActivityLog.log(request.user, "note_created", f"Created note '{note.title}'")
            messages.success(request, "Note created successfully.")
            return redirect("notes:note_list")
    else:
        form = NoteForm(user=request.user)
    return render(request, "notes/note_form.html", {"form": form, "title": "Add Note"})


@login_required
def note_update(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    if request.method == "POST":
        form = NoteForm(request.POST, instance=note, user=request.user)
        if form.is_valid():
            note = form.save()
            form.save_tags(note)
            ActivityLog.log(request.user, "note_updated", f"Updated note '{note.title}'")
            messages.success(request, "Note updated successfully.")
            return redirect("notes:note_detail", pk=note.pk)
    else:
        form = NoteForm(instance=note, user=request.user)
    return render(request, "notes/note_form.html", {"form": form, "title": "Edit Note"})


@login_required
def note_delete(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    if request.method == "POST":
        title = note.title
        note.delete()
        ActivityLog.log(request.user, "note_deleted", f"Deleted note '{title}'")
        messages.success(request, "Note deleted.")
        return redirect("notes:note_list")
    return render(request, "notes/note_confirm_delete.html", {"note": note})


@login_required
def category_list(request):
    categories = Category.objects.filter(user=request.user)
    return render(request, "notes/category_list.html", {"categories": categories})


@login_required
def category_create(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            cat = form.save(commit=False)
            cat.user = request.user
            cat.save()
            messages.success(request, "Category created.")
            return redirect("notes:category_list")
    else:
        form = CategoryForm()
    return render(request, "notes/category_form.html", {"form": form})


@login_required
def note_search_api(request):
    """JSON endpoint consumed by JS live search on the notes page."""
    q = request.GET.get("q", "")
    notes = Note.objects.filter(user=request.user)
    if q:
        notes = notes.filter(title__icontains=q)
    data = [{"id": n.id, "title": n.title, "category": n.category.name if n.category else "Uncategorized"} for n in notes[:20]]
    return JsonResponse({"results": data})
