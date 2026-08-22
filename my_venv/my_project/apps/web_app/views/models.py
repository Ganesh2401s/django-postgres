"""
Model Benchmarks view: renders comparison and classification reports for all 5 classifiers.
"""
from django.shortcuts import render
from django.http import HttpRequest, HttpResponse
from ..services.ml_service import train_models


def models_view(request: HttpRequest) -> HttpResponse:
    """
    Model comparison and benchmark report for all 5 classifiers.
    """
    try:
        models_data = train_models()
        models_list = []
        for key, item in models_data["models"].items():
            models_list.append({
                "key": key,
                "name": item["name"],
                "accuracy": item["accuracy"],
                "badge": item["badge"],
                "report": item["report"]
            })
        models_list.sort(key=lambda x: x["accuracy"], reverse=True)
    except Exception:
        models_list = []
        models_data = {"test_size": 0, "train_size": 0}

    context = {
        "models": models_list,
        "metadata": models_data,
        "active_tab": "models"
    }
    return render(request, "models.html", context)
