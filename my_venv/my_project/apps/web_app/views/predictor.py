"""
Prediction Studio views: handles student performance forecasting and input form processing.
"""
from django.shortcuts import render
from django.http import HttpRequest, HttpResponse
from ..services.ml_service import predict_single_student


def predict_view(request: HttpRequest) -> HttpResponse:
    """
    Interactive multi-model student performance prediction studio.
    Accepts GET (empty default form) and POST (computes ensemble prediction).
    """
    result = None
    error = None

    # Defaults
    form_data = {
        "raised_hands": 50,
        "visited_resources": 60,
        "discussions": 30,
        "absence_days": "Under-7"
    }

    if request.method == "POST":
        try:
            raw_raised = request.POST.get("raised_hands", "50")
            raw_resources = request.POST.get("visited_resources", "60")
            raw_discussions = request.POST.get("discussions", "30")
            raw_absence = request.POST.get("absence_days", "Under-7")

            raised_hands = max(0, min(100, int(raw_raised)))
            visited_resources = max(0, min(100, int(raw_resources)))
            discussions = max(0, min(100, int(raw_discussions)))
            absence_days = "Above-7" if "above" in str(raw_absence).lower() else "Under-7"

            form_data = {
                "raised_hands": raised_hands,
                "visited_resources": visited_resources,
                "discussions": discussions,
                "absence_days": absence_days
            }

            result = predict_single_student(
                raised_hands=raised_hands,
                visited_resources=visited_resources,
                discussions=discussions,
                absence_days=absence_days
            )
        except Exception as e:
            error = f"Prediction error: {str(e)}"

    context = {
        "form": form_data,
        "result": result,
        "error": error,
        "active_tab": "predict"
    }
    return render(request, "predict.html", context)
