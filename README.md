# Sticky Notes

A Django application for creating, reading, updating and deleting notes.

## Run it

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic
python manage.py runserver
```

Open http://127.0.0.1:8000/

To add authors, run `python manage.py createsuperuser` and sign in at
http://127.0.0.1:8000/admin/

Run the tests with `python manage.py test`.

## Contents

- `notes/` - the app (model, form, views, URLs, templates, CSS, tests)
- `diagrams/` - use case, sequence and class diagrams
- `research_answers.md` - Part 2

## Testing

```bash
python manage.py test notes
```

| Use case or layer | Test class |
| --- | --- |
| View all notes | `ViewAllNotesTests` |
| View a note | `ViewNoteTests` |
| Create a note | `CreateNoteTests` |
| Edit a note | `EditNoteTests` |
| Delete a note | `DeleteNoteTests` |
| Manage authors and notes | `AdministratorTests` |
| Models, form, URLs, missing pages | `ModelTests`, `FormTests`, `UrlTests`, `MissingNoteTests` |
