"""
ML Engine Facade: Provides full backward-compatibility for existing imports
by delegating to specialized services (dataset_service, ml_service, visualization_service).
"""
from .constants import (
    GRADE_MAP,
    CLASS_LABEL_NAMES,
    CLASS_COLOR_MAP,
    EDA_CHART_CATALOG,
    RISK_PROFILES,
)
from .services.dataset_service import (
    get_data_filepath,
    load_dataset,
    get_dataset_summary,
    clear_dataset_cache,
)
from .services.ml_service import (
    train_models,
    predict_single_student,
    decode_prediction,
    format_report_for_template,
    clear_models_cache,
)
from .services.visualization_service import (
    generate_eda_chart,
    get_chart_catalog,
)

__all__ = [
    "GRADE_MAP",
    "CLASS_LABEL_NAMES",
    "CLASS_COLOR_MAP",
    "EDA_CHART_CATALOG",
    "RISK_PROFILES",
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
