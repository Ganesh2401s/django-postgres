from django.shortcuts import render
from django.http import HttpResponse
from .models import Student
import json

# Create your views here.
def home_page(request):
    context = { "admin_name" : "Ganesh Singh"}
    return render(request, "home.html", context)

def student_page(request):
    students = Student.objects.all().values()
    context = { "students" : students }
    return render(request, "student.html", context)

def student_api(request): 
    students = Student.objects.all().values()
    context = { "students" : students }
    # return JsonResponse(context)
    return HttpResponse(json.dumps(list(students)), content_type='application/json')