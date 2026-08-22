"""
Services package aggregating dataset management, machine learning pipelines, and visual analytics.
"""
from .dataset_service import (
    get_data_filepath,
    load_dataset,
    get_dataset_summary,
    clear_dataset_cache,
)
from .ml_service import (
    train_models,
    predict_single_student,
    decode_prediction,
    format_report_for_template,
    clear_models_cache,
)
from .visualization_service import (
    generate_eda_chart,
    get_chart_catalog,
)

__all__ = [
    "get_data_filepath",
    "load_dataset",
    "get_dataset_summary",
    "clear_dataset_cache",
    "train_models",
    "predict_single_student",
    "decode_prediction",
    "format_report_for_template",
    "clear_models_cache",
    "generate_eda_chart",
    "get_chart_catalog",
]
