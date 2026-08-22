"""
Dashboard and home views.
"""
from django.shortcuts import render
from django.http import HttpRequest, HttpResponse
from ..services.dataset_service import get_dataset_summary
from ..services.ml_service import train_models


def dashboard_view(request: HttpRequest) -> HttpResponse:
    """
    Executive overview dashboard showing dataset metrics and ML model benchmark leaderboard.
    """
    try:
        summary = get_dataset_summary()
        models_data = train_models()
        model_summaries = [
            {
                "key": k,
                "name": v["name"],
                "accuracy": v["accuracy"],
                "badge": v["badge"]
            }
            for k, v in models_data["models"].items()
        ]
        model_summaries.sort(key=lambda x: x["accuracy"], reverse=True)
        top_model = model_summaries[0] if model_summaries else None
    except Exception:
        summary = {}
        model_summaries = []
        top_model = None

    context = {
        "summary": summary,
        "models": model_summaries,
        "top_model": top_model,
        "active_tab": "dashboard"
    }
    return render(request, "dashboard.html", context)


def home_page(request: HttpRequest) -> HttpResponse:
    """Renders the dashboard view as the primary landing page."""
    return dashboard_view(request)
