"""
Dataset explorer view: renders raw student records table with multi-criteria filtering.
"""
from django.shortcuts import render
from django.http import HttpRequest, HttpResponse
from ..services.dataset_service import load_dataset


def dataset_view(request: HttpRequest) -> HttpResponse:
    """
    Interactive dataset explorer showing raw student records with stage, topic, and class filters.
    """
    try:
        df = load_dataset()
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
    except Exception:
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
