"""
Dataset management service: handles dataset loading, path resolution, thread-safe caching, and descriptive statistics.
"""
from pathlib import Path
import threading
from typing import Dict, Any, Optional
import pandas as pd

# Re-entrant thread lock for safe dataset caching
_DATASET_LOCK = threading.RLock()
_DATASET_CACHE: Optional[pd.DataFrame] = None


def get_data_filepath() -> Path:
    """
    Locates the dataset CSV file ('AI-data.csv', 'AI-Data.csv', or 'ai-data.csv')
    across expected project and execution directory paths.
    """
    base_dir = Path(__file__).resolve().parent.parent.parent
    possible_dirs = [
        base_dir,
        base_dir / "my_project",
        base_dir.parent,
        Path.cwd(),
        Path(__file__).resolve().parent.parent,
    ]
    possible_names = ["AI-data.csv", "AI-Data.csv", "ai-data.csv"]

    for d in possible_dirs:
        for name in possible_names:
            candidate = d / name
            if candidate.exists() and candidate.is_file():
                return candidate

    # Fallback to web_app directory
    return Path(__file__).resolve().parent.parent / "AI-data.csv"


def load_dataset(force_reload: bool = False) -> pd.DataFrame:
    """
    Loads the student academic dataset in a thread-safe manner with memory caching.
    
    Args:
        force_reload: If True, invalidates the cache and reloads from disk.
    
    Returns:
        pd.DataFrame: A copy of the loaded student DataFrame.
    """
    global _DATASET_CACHE
    with _DATASET_LOCK:
        if _DATASET_CACHE is not None and not force_reload:
            return _DATASET_CACHE.copy()

        filepath = get_data_filepath()
        if not filepath.exists():
            raise FileNotFoundError(f"Student dataset not found at {filepath}")

        _DATASET_CACHE = pd.read_csv(filepath)
        return _DATASET_CACHE.copy()


def get_dataset_summary() -> Dict[str, Any]:
    """
    Calculates executive summary statistics and engagement metrics from the dataset.
    
    Returns:
        dict: Summary statistics including total counts, class distribution, 
              gender breakdown, topics, and average participation metrics.
    """
    df = load_dataset()
    total_students = len(df)
    class_counts = df['Class'].value_counts().to_dict() if 'Class' in df.columns else {}
    gender_counts = df['gender'].value_counts().to_dict() if 'gender' in df.columns else {}
    stages = df['StageID'].dropna().unique().tolist() if 'StageID' in df.columns else []
    topics = df['Topic'].dropna().unique().tolist() if 'Topic' in df.columns else []

    avg_raised = round(float(df['raisedhands'].mean()), 1) if 'raisedhands' in df.columns else 0.0
    avg_resources = round(float(df['VisITedResources'].mean()), 1) if 'VisITedResources' in df.columns else 0.0
    avg_discussions = round(float(df['Discussion'].mean()), 1) if 'Discussion' in df.columns else 0.0

    low_count = class_counts.get('L', 0)
    at_risk_rate = round((low_count / total_students * 100), 1) if total_students > 0 else 0.0

    return {
        "total_students": total_students,
        "class_counts": class_counts,
        "gender_counts": gender_counts,
        "stages": stages,
        "topics": sorted(topics),
        "total_topics": len(topics),
        "avg_raised": avg_raised,
        "avg_resources": avg_resources,
        "avg_discussions": avg_discussions,
        "at_risk_rate": at_risk_rate,
        "high_count": class_counts.get('H', 0),
        "med_count": class_counts.get('M', 0),
        "low_count": low_count,
    }


def clear_dataset_cache() -> None:
    """Invalidates the in-memory dataset cache."""
    global _DATASET_CACHE
    with _DATASET_LOCK:
        _DATASET_CACHE = None
