"""
Views package aggregating all controller endpoints and views for web_app.
"""
from .dashboard import dashboard_view, home_page
from .predictor import predict_view
from .analytics import analysis_view
from .models import models_view
from .dataset import dataset_view
from .student import student_page
from .api import student_api, api_predict, api_models

__all__ = [
    "dashboard_view",
    "home_page",
    "predict_view",
    "analysis_view",
    "models_view",
    "dataset_view",
    "student_page",
    "student_api",
    "api_predict",
    "api_models",
]
