"""
Django Admin site registrations and customizations for Student records.
"""
from django.contrib import admin
from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    """Admin interface customization for the Student model."""
    list_display = ("name", "roll_number", "department", "email")
    list_display_links = ("name", "roll_number")
    search_fields = ("name", "roll_number", "department", "email")
    list_filter = ("department",)
    ordering = ("name",)
    list_per_page = 25