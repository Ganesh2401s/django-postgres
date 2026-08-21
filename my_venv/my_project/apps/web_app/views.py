import json
from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Student
from .ml_engine import (
    get_dataset_summary,
    train_models,
    predict_single_student,
    generate_eda_chart,
    load_dataset
)

def dashboard_view(request):
    """Executive overview dashboard showing dataset metrics and ML model status."""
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
    except Exception as e:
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

def home_page(request):
    """Render dashboard view as the home view."""
    return dashboard_view(request)

def predict_view(request):
    """Interactive multi-model student performance prediction studio."""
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

def analysis_view(request):
    """Exploratory Data Analysis studio featuring all 9 visual graphs from student_analysis.py."""
    chart_types = [
        {"id": "class_count", "name": "1. Marks Class Count", "desc": "Overall distribution of Low (L), Medium (M), and High (H) student scores."},
        {"id": "semester", "name": "2. Class by Semester", "desc": "Performance comparison across First (Fall) and Second (Spring) semesters."},
        {"id": "gender", "name": "3. Class by Gender", "desc": "Academic class breakdown between Male (M) and Female (F) students."},
        {"id": "nationality", "name": "4. Class by Nationality", "desc": "Academic score distributions across all student nationalities."},
        {"id": "grade", "name": "5. Class by Grade Level", "desc": "Performance breakdown across grades G-02 to G-12."},
        {"id": "section", "name": "6. Class by Section", "desc": "Performance distribution across classroom sections (A, B, C)."},
        {"id": "topic", "name": "7. Class by Course Topic", "desc": "Academic attainment across diverse subjects and topics."},
        {"id": "stage", "name": "8. Class by Stage", "desc": "Performance categorized by Lower Level, Middle School, and High School."},
        {"id": "absent_days", "name": "9. Class by Absence Days", "desc": "Impact of attendance (Under-7 vs Above-7 absences) on final grade class."},
        {"id": "correlation", "name": "Feature Correlation Heatmap", "desc": "Correlation matrix between raised hands, visited resources, announcements, and discussions."}
    ]

    selected_chart = request.GET.get("chart", "class_count")
    valid_ids = [c["id"] for c in chart_types]
    if selected_chart not in valid_ids:
        selected_chart = "class_count"

    chart_uri = None
    error = None
    try:
        chart_uri = generate_eda_chart(selected_chart)
    except Exception as e:
        error = f"Error generating chart: {str(e)}"

    current_chart_info = next((c for c in chart_types if c["id"] == selected_chart), chart_types[0])

    context = {
        "chart_types": chart_types,
        "selected_chart": selected_chart,
        "current_chart": current_chart_info,
        "chart_uri": chart_uri,
        "error": error,
        "active_tab": "analysis"
    }
    return render(request, "analysis.html", context)

def models_view(request):
    """Model comparison and benchmark report for all 5 classifiers."""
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
    except Exception as e:
        models_list = []
        models_data = {"test_size": 0, "train_size": 0}

    context = {
        "models": models_list,
        "metadata": models_data,
        "active_tab": "models"
    }
    return render(request, "models.html", context)

def dataset_view(request):
    """Interactive dataset explorer showing raw student records."""
    try:
        df = load_dataset()
        # Filtering
        stage_filter = request.GET.get("stage", "").strip()
        topic_filter = request.GET.get("topic", "").strip()
        class_filter = request.GET.get("class", "").strip()

        if stage_filter and "StageID" in df.columns:
            df = df[df["StageID"] == stage_filter]
        if topic_filter and "Topic" in df.columns:
            df = df[df["Topic"] == topic_filter]
        if class_filter and "Class" in df.columns:
            df = df[df["Class"] == class_filter]

        total_matching = len(df)
        records = df.head(100).to_dict(orient="records")
        all_df = load_dataset()
        stages = sorted([str(s) for s in all_df["StageID"].dropna().unique().tolist()]) if "StageID" in all_df.columns else []
        topics = sorted([str(t) for t in all_df["Topic"].dropna().unique().tolist()]) if "Topic" in all_df.columns else []
    except Exception as e:
        records = []
        stages = []
        topics = []
        total_matching = 0

    context = {
        "records": records,
        "total_matching": total_matching,
        "stages": stages,
        "topics": topics,
        "selected_stage": request.GET.get("stage", ""),
        "selected_topic": request.GET.get("topic", ""),
        "selected_class": request.GET.get("class", ""),
        "active_tab": "dataset"
    }
    return render(request, "dataset.html", context)

def student_page(request):
    """Database backed student records with graceful error handling."""
    try:
        students = list(Student.objects.all().values())
    except Exception:
        students = []

    context = {
        "students": students,
        "active_tab": "student"
    }
    return render(request, "student.html", context)

def student_api(request): 
    """Returns database students as JSON."""
    try:
        students = list(Student.objects.all().values())
    except Exception:
        students = []
    return HttpResponse(json.dumps(students), content_type='application/json')

@csrf_exempt
def api_predict(request):
    """REST API endpoint for multi-model student performance inference."""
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

def api_models(request):
    """REST API endpoint returning trained model accuracy scores and benchmarks."""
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