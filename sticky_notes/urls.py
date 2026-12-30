"""URL configuration for the sticky_notes project."""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    # Django admin interface
    path("admin/", admin.site.urls),

    # All URLs from the notes app are served from the site root
    path("", include("notes.urls")),
]
