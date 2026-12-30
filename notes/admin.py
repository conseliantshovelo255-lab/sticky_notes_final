"""Admin site registration for the notes models."""
from django.contrib import admin

from .models import Author, Note

admin.site.register(Author)
admin.site.register(Note)
