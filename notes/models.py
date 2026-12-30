"""Database models for the notes application."""
from django.db import models


class Author(models.Model):
    """
    A person who writes sticky notes.

    Fields:
    - name: CharField holding the author's name.
    """

    name = models.CharField(max_length=255)

    def __str__(self):
        """Return the author's name."""
        return self.name


class Note(models.Model):
    """
    A single sticky note.

    Fields:
    - title: CharField for the note title (maximum 255 characters).
    - content: TextField for the body of the note.
    - created_at: DateTimeField set when the note is first saved.
    - updated_at: DateTimeField refreshed every time the note is saved.

    Relationships:
    - author: optional ForeignKey to Author. Deleting an author also
      deletes that author's notes.
    """

    title = models.CharField(max_length=255)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="notes",
    )

    class Meta:
        """Show the newest notes first."""

        ordering = ["-created_at"]

    def __str__(self):
        """Return the note title."""
        return self.title
