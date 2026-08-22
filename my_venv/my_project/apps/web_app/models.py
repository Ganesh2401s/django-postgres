"""
Database models for student entity management.
"""
from django.db import models


class Student(models.Model):
    """
    Student model representing academic administrative student records.
    """
    name = models.CharField(
        max_length=100,
        verbose_name="Full Name",
        help_text="Student's official registered full name"
    )
    email = models.EmailField(
        verbose_name="Email Address",
        help_text="Contact email address"
    )
    roll_number = models.CharField(
        max_length=7,
        verbose_name="Roll Number",
        help_text="Unique student registration/roll code (e.g. CS101)"
    )
    department = models.CharField(
        max_length=50,
        verbose_name="Department",
        help_text="Academic department or major program"
    )

    class Meta:
        verbose_name = "Student"
        verbose_name_plural = "Students"
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.roll_number}) - {self.department}"