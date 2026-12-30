"""
Unit tests for the Sticky Notes application.

The test classes follow the use cases in diagrams/use_case_diagram.png.
"""
from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import resolve, reverse

from . import views
from .forms import NoteForm
from .models import Author, Note


class NoteTestCase(TestCase):
    """Base class that creates one author and one note for each test."""

    def setUp(self):
        """Create the shared test data."""
        self.author = Author.objects.create(name="Test Author")
        self.note = Note.objects.create(
            title="Test Note",
            content="This is a test note.",
            author=self.author,
        )


class ModelTests(NoteTestCase):
    """Test the Author and Note models."""

    def test_note_stores_its_fields(self):
        """A saved note keeps its title, content, author and dates."""
        note = Note.objects.get(pk=self.note.pk)
        self.assertEqual(note.title, "Test Note")
        self.assertEqual(note.content, "This is a test note.")
        self.assertEqual(note.author, self.author)
        self.assertIsNotNone(note.created_at)
        self.assertIsNotNone(note.updated_at)

    def test_string_representations(self):
        """Models are shown by their name or title."""
        self.assertEqual(str(self.author), "Test Author")
        self.assertEqual(str(self.note), "Test Note")

    def test_newest_note_is_listed_first(self):
        """Notes are ordered from newest to oldest."""
        newer = Note.objects.create(title="Newer", content="Text")
        self.assertEqual(list(Note.objects.all()), [newer, self.note])

    def test_deleting_author_deletes_their_notes(self):
        """The foreign key cascades when an author is removed."""
        self.author.delete()
        self.assertEqual(Note.objects.count(), 0)


class FormTests(TestCase):
    """Test the validation rules of NoteForm."""

    def test_title_and_content_are_enough(self):
        """The author is optional."""
        form = NoteForm(data={"title": "Title", "content": "Content"})
        self.assertTrue(form.is_valid())

    def test_title_and_content_are_required(self):
        """An empty form reports both missing fields."""
        form = NoteForm(data={})
        self.assertFalse(form.is_valid())
        self.assertEqual(set(form.errors), {"title", "content"})

    def test_title_has_a_maximum_length(self):
        """A title longer than 255 characters is rejected."""
        form = NoteForm(data={"title": "x" * 256, "content": "Content"})
        self.assertFalse(form.is_valid())
        self.assertIn("title", form.errors)


class UrlTests(TestCase):
    """Test that each URL is routed to the correct view."""

    def test_urls_resolve_to_views(self):
        """All five URL patterns point at their views."""
        routes = {
            "/": views.note_list,
            "/note/new/": views.note_create,
            "/note/1/": views.note_detail,
            "/note/1/edit/": views.note_update,
            "/note/1/delete/": views.note_delete,
        }
        for url, view in routes.items():
            with self.subTest(url=url):
                self.assertEqual(resolve(url).func, view)


class ViewAllNotesTests(NoteTestCase):
    """Use case: view all notes."""

    def test_list_shows_notes(self):
        """The list page uses its template and shows the note."""
        response = self.client.get(reverse("note_list"))
        self.assertTemplateUsed(response, "notes/note_list.html")
        self.assertContains(response, "Test Note")
        self.assertContains(response, "By Test Author")

    def test_empty_list_shows_a_message(self):
        """With no notes the page invites the user to add one."""
        Note.objects.all().delete()
        response = self.client.get(reverse("note_list"))
        self.assertContains(response, "No notes yet")


class ViewNoteTests(NoteTestCase):
    """Use case: view a note."""

    def test_detail_shows_note(self):
        """The detail page shows the title and content."""
        url = reverse("note_detail", args=[self.note.pk])
        response = self.client.get(url)
        self.assertTemplateUsed(response, "notes/note_detail.html")
        self.assertContains(response, "Test Note")
        self.assertContains(response, "This is a test note.")

    def test_html_in_a_note_is_escaped(self):
        """Text typed by a user is never run as HTML."""
        note = Note.objects.create(
            title="<script>alert(1)</script>", content="Text"
        )
        response = self.client.get(reverse("note_detail", args=[note.pk]))
        self.assertNotContains(response, "<script>alert(1)</script>")
        self.assertContains(response, "&lt;script&gt;")


class CreateNoteTests(NoteTestCase):
    """Use case: create a note."""

    def test_get_shows_empty_form(self):
        """Opening the page shows a blank form."""
        response = self.client.get(reverse("note_create"))
        self.assertTemplateUsed(response, "notes/note_form.html")
        self.assertFalse(response.context["form"].is_bound)

    def test_valid_post_creates_note(self):
        """Saving a valid form adds a note and returns to the list."""
        response = self.client.post(
            reverse("note_create"),
            {"title": "New", "content": "Body", "author": self.author.pk},
        )
        self.assertRedirects(response, reverse("note_list"))
        note = Note.objects.get(title="New")
        self.assertEqual(note.content, "Body")
        self.assertEqual(note.author, self.author)

    def test_invalid_post_saves_nothing(self):
        """An invalid form is shown again with its errors."""
        response = self.client.post(reverse("note_create"), {})
        self.assertContains(response, "This field is required")
        self.assertEqual(Note.objects.count(), 1)


class EditNoteTests(NoteTestCase):
    """Use case: edit a note."""

    def setUp(self):
        """Also store the edit URL."""
        super().setUp()
        self.url = reverse("note_update", args=[self.note.pk])

    def test_get_shows_filled_form(self):
        """The form starts with the current values."""
        response = self.client.get(self.url)
        self.assertContains(response, "Test Note")
        self.assertContains(response, "This is a test note.")

    def test_valid_post_updates_note(self):
        """Saving changes the existing note and adds no new one."""
        response = self.client.post(
            self.url, {"title": "Changed", "content": "New text"}
        )
        self.assertRedirects(
            response, reverse("note_detail", args=[self.note.pk])
        )
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, "Changed")
        self.assertEqual(self.note.content, "New text")
        self.assertEqual(Note.objects.count(), 1)

    def test_invalid_post_keeps_old_values(self):
        """A missing title leaves the note unchanged."""
        self.client.post(self.url, {"title": "", "content": "New text"})
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, "Test Note")


class DeleteNoteTests(NoteTestCase):
    """Use case: delete a note."""

    def setUp(self):
        """Also store the delete URL."""
        super().setUp()
        self.url = reverse("note_delete", args=[self.note.pk])

    def test_get_only_asks_for_confirmation(self):
        """Visiting the page does not delete anything."""
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, "notes/note_confirm_delete.html")
        self.assertEqual(Note.objects.count(), 1)

    def test_post_deletes_note(self):
        """Confirming removes the note and returns to the list."""
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse("note_list"))
        self.assertEqual(Note.objects.count(), 0)

    def test_post_without_csrf_token_is_refused(self):
        """Another website cannot submit the delete form."""
        client = Client(enforce_csrf_checks=True)
        response = client.post(self.url)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Note.objects.count(), 1)


class MissingNoteTests(TestCase):
    """Asking for a note that does not exist."""

    def test_missing_note_returns_404(self):
        """Detail, edit and delete all give a 404 page."""
        for name in ("note_detail", "note_update", "note_delete"):
            with self.subTest(view=name):
                response = self.client.get(reverse(name, args=[999]))
                self.assertEqual(response.status_code, 404)


class AdministratorTests(NoteTestCase):
    """Use cases: manage authors and manage notes."""

    def setUp(self):
        """Also sign in as an administrator."""
        super().setUp()
        admin = User.objects.create_superuser(username="admin")
        self.client.force_login(admin)

    def test_admin_can_add_an_author(self):
        """An author added in the admin site is saved."""
        self.client.post(
            reverse("admin:notes_author_add"), {"name": "Second Author"}
        )
        self.assertTrue(Author.objects.filter(name="Second Author").exists())

    def test_admin_can_open_notes(self):
        """The admin site lists the notes."""
        response = self.client.get(reverse("admin:notes_note_changelist"))
        self.assertContains(response, "Test Note")
