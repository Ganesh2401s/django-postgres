"""
Student management view for database-backed records.
"""
from django.shortcuts import render
from django.http import HttpRequest, HttpResponse
from ..models import Student


def student_page(request: HttpRequest) -> HttpResponse:
    """
    Database-backed student records table with graceful error fallback.
    """
    try:
        students = list(Student.objects.all().values())
    except Exception:
        students = []

    context = {
        "students": students,
        "active_tab": "student"
    }
    return render(request, "student.html", context)
