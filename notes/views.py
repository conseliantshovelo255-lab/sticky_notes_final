"""Views that provide create, read, update and delete (CRUD) for notes."""
from django.shortcuts import get_object_or_404, redirect, render

from .forms import NoteForm
from .models import Note


def note_list(request):
    """
    Display all sticky notes.

    :param request: HTTP request object.
    :return: Rendered list of notes.
    """
    context = {
        "notes": Note.objects.select_related("author"),
        "page_title": "My Notes",
    }
    return render(request, "notes/note_list.html", context)


def note_detail(request, pk):
    """
    Display one sticky note.

    :param request: HTTP request object.
    :param pk: Primary key of the note.
    :return: Rendered note, or a 404 page if it does not exist.
    """
    note = get_object_or_404(Note, pk=pk)
    return render(request, "notes/note_detail.html", {"note": note})


def note_create(request):
    """
    Create a new sticky note.

    :param request: HTTP request object.
    :return: Empty or invalid form, or a redirect to the list on success.
    """
    if request.method == "POST":
        form = NoteForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("note_list")
    else:
        form = NoteForm()
    return render(request, "notes/note_form.html", {"form": form})


def note_update(request, pk):
    """
    Edit an existing sticky note.

    :param request: HTTP request object.
    :param pk: Primary key of the note.
    :return: Pre-filled form, or a redirect to the note on success.
    """
    note = get_object_or_404(Note, pk=pk)
    if request.method == "POST":
        form = NoteForm(request.POST, instance=note)
        if form.is_valid():
            form.save()
            return redirect("note_detail", pk=note.pk)
    else:
        form = NoteForm(instance=note)
    return render(request, "notes/note_form.html", {"form": form})


def note_delete(request, pk):
    """
    Delete a sticky note after the user confirms.

    A GET request only shows the confirmation page. The note is removed by
    a POST request, which is protected by Django's CSRF check.

    :param request: HTTP request object.
    :param pk: Primary key of the note.
    :return: Confirmation page, or a redirect to the list after deleting.
    """
    note = get_object_or_404(Note, pk=pk)
    if request.method == "POST":
        note.delete()
        return redirect("note_list")
    return render(request, "notes/note_confirm_delete.html", {"note": note})
