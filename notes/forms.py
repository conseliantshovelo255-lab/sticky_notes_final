"""Forms for the notes application."""
from django import forms

from .models import Note


class NoteForm(forms.ModelForm):
    """Form used to create and update Note objects."""

    class Meta:
        """Link the form to the Note model."""

        model = Note
        fields = ["title", "content", "author"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Note title"}),
            "content": forms.Textarea(
                attrs={"rows": 6, "placeholder": "Write your note here"}
            ),
        }
