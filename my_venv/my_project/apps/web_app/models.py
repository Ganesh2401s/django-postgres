from django.db import models

# Create your models here.
class Student(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    roll_number = models.CharField(max_length=7)
    department = models.CharField(max_length=50)
    
    def __str__(self):
        return f"{self.name}"
    
 
    