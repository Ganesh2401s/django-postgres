"""
Exploratory Data Analysis (EDA) views: renders the 10 visual graphs.
"""
from django.shortcuts import render
from django.http import HttpRequest, HttpResponse
from ..services.visualization_service import generate_eda_chart, get_chart_catalog


def analysis_view(request: HttpRequest) -> HttpResponse:
    """
    Exploratory Data Analysis studio featuring all 10 visual graphs from student_analysis.py.
    """
    chart_types = get_chart_catalog()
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
