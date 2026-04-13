from django.contrib import admin
from .models import Student

class StudentAdmin(admin.ModelAdmin):
  list_display = ("name", "email", "roll_number", "department")


# Register your models here.
admin.site.register(Student, StudentAdmin)