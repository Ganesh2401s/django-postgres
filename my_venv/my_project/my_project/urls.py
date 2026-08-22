"""
URL configuration for my_project project.
"""
from django.conf import settings
from django.contrib import admin
from django.urls import path, include
from apps.web_app import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.dashboard_view, name="Dashboard"),
    path('predict/', views.predict_view, name="Predict Performance"),
    path('analysis/', views.analysis_view, name="Visualizations & EDA"),
    path('models/', views.models_view, name="Model Benchmarks"),
    path('dataset/', views.dataset_view, name="Dataset Explorer"),
    path('student/', views.student_page, name="Student Page"),
    
    # REST API endpoints
    path('api/predict/', views.api_predict, name="API Predict"),
    path('api/models/', views.api_models, name="API Models"),
    path('api/student/', views.student_api, name="Student API"),
]

# Enable live reload in local development mode only (not on Vercel)
if settings.DEBUG and not getattr(settings, 'ON_VERCEL', False):
    try:
        urlpatterns.append(path('__reload__/', include('django_browser_reload.urls')))
    except Exception:
        pass