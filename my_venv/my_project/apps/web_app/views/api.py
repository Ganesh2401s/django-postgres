"""
REST API endpoints for programmatic inferences, benchmarks, and student records.
"""
import json
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from ..models import Student
from ..services.ml_service import train_models, predict_single_student


def student_api(request: HttpRequest) -> HttpResponse:
    """Returns all database students as JSON."""
    try:
        students = list(Student.objects.all().values())
    except Exception:
        students = []
    return HttpResponse(json.dumps(students), content_type='application/json')


@csrf_exempt
def api_predict(request: HttpRequest) -> JsonResponse:
    """
    REST API endpoint for multi-model student performance inference.
    Accepts JSON body or POST form data.
    """
    if request.method != "POST":
        return JsonResponse({"error": "Only POST requests are allowed."}, status=405)

    try:
        if request.content_type == "application/json" and request.body:
            data = json.loads(request.body.decode('utf-8'))
        else:
            data = request.POST

        raised_hands = max(0, min(100, int(data.get("raised_hands", 0))))
        visited_resources = max(0, min(100, int(data.get("visited_resources", 0))))
        discussions = max(0, min(100, int(data.get("discussions", 0))))
        absence_days = "Above-7" if "above" in str(data.get("absence_days", "Under-7")).lower() else "Under-7"

        prediction = predict_single_student(
            raised_hands=raised_hands,
            visited_resources=visited_resources,
            discussions=discussions,
            absence_days=absence_days
        )
        return JsonResponse({"success": True, "data": prediction})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=400)


def api_models(request: HttpRequest) -> JsonResponse:
    """
    REST API endpoint returning trained model accuracy scores and benchmarks.
    """
    try:
        data = train_models()
        benchmark = {
            k: {
                "name": v["name"],
                "accuracy": v["accuracy"],
                "badge": v["badge"]
            }
            for k, v in data["models"].items()
        }
        return JsonResponse({"success": True, "benchmark": benchmark})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)
