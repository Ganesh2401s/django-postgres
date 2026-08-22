"""
Machine Learning service: handles classifier training, evaluation, caching, and multi-model consensus prediction.
"""
import threading
from typing import Dict, Any, Optional
import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import Perceptron, LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import classification_report, accuracy_score

from ..constants import ML_EXCLUDED_COLUMNS, RISK_PROFILES
from .dataset_service import load_dataset

# Re-entrant thread lock for model training and caching safety
_ML_LOCK = threading.RLock()
_MODELS_CACHE: Optional[Dict[str, Any]] = None


def format_report_for_template(report_dict: Dict[str, Any]) -> Dict[str, Any]:
    """
    Sanitizes classification_report dictionary so nested keys like 'macro avg',
    'weighted avg', and 'f1-score' are accessible in Django template syntax.
    """
    formatted = {}
    for key, val in report_dict.items():
        clean_key = str(key).replace(" ", "_").replace("-", "_")
        if isinstance(val, dict):
            clean_val = {}
            for k2, v2 in val.items():
                clean_k2 = str(k2).replace("-", "_").replace(" ", "_")
                clean_val[clean_k2] = round(v2, 2) if isinstance(v2, float) else v2
            formatted[clean_key] = clean_val
        else:
            formatted[clean_key] = round(val, 2) if isinstance(val, float) else val
    return formatted


def train_models(force_retrain: bool = False) -> Dict[str, Any]:
    """
    Trains and benchmarks 5 machine learning classifiers according to student_analysis.py:
    1. Decision Tree Classifier
    2. Random Forest Classifier (Ensemble)
    3. Linear Model Perceptron
    4. Logistic Regression
    5. MLP Classifier (Neural Network)
    
    Returns:
        dict: Models cache containing trained estimators, label encoders, target names, and benchmark reports.
    """
    global _MODELS_CACHE
    with _ML_LOCK:
        if _MODELS_CACHE is not None and not force_retrain:
            return _MODELS_CACHE

        df = load_dataset()
        df_clean = df.copy()

        # Drop non-predictive categorical columns
        for col in ML_EXCLUDED_COLUMNS:
            if col in df_clean.columns:
                df_clean = df_clean.drop(col, axis=1)

        # Encode categorical features like StudentAbsenceDays and Class
        label_encoders = {}
        for column in df_clean.columns:
            if not pd.api.types.is_numeric_dtype(df_clean[column]):
                le = LabelEncoder()
                df_clean[column] = le.fit_transform(df_clean[column].astype(str))
                label_encoders[column] = le

        # Split train/test (70/30)
        ind = int(len(df_clean) * 0.70)
        feats = np.asarray(df_clean.values[:, 0:4], dtype=np.float64)  # raisedhands, VisITedResources, Discussion, StudentAbsenceDays
        lbls = np.asarray(df_clean.values[:, 4], dtype=np.int64)        # Class (encoded)

        # Fixed seed shuffle for reproducibility
        np.random.seed(42)
        indices = np.random.permutation(len(feats))
        feats = feats[indices]
        lbls = lbls[indices]

        feats_train = feats[0:ind]
        feats_test = feats[ind:]
        lbls_train = lbls[0:ind]
        lbls_test = lbls[ind:]

        # 1. Decision Tree
        model_dt = DecisionTreeClassifier(random_state=42)
        model_dt.fit(feats_train, lbls_train)
        pred_dt = model_dt.predict(feats_test)
        acc_dt = accuracy_score(lbls_test, pred_dt)

        # 2. Random Forest
        model_rf = RandomForestClassifier(n_estimators=100, random_state=42)
        model_rf.fit(feats_train, lbls_train)
        pred_rf = model_rf.predict(feats_test)
        acc_rf = accuracy_score(lbls_test, pred_rf)

        # 3. Perceptron
        model_pc = Perceptron(random_state=42)
        model_pc.fit(feats_train, lbls_train)
        pred_pc = model_pc.predict(feats_test)
        acc_pc = accuracy_score(lbls_test, pred_pc)

        # 4. Logistic Regression
        model_lr = LogisticRegression(max_iter=1000, random_state=42)
        model_lr.fit(feats_train, lbls_train)
        pred_lr = model_lr.predict(feats_test)
        acc_lr = accuracy_score(lbls_test, pred_lr)

        # 5. MLP Neural Network (optimized for fast web inference)
        model_nn = MLPClassifier(hidden_layer_sizes=(32,), activation="logistic", max_iter=150, random_state=42)
        model_nn.fit(feats_train, lbls_train)
        pred_nn = model_nn.predict(feats_test)
        acc_nn = accuracy_score(lbls_test, pred_nn)

        # Decode class names
        class_le = label_encoders.get('Class')
        unique_labels = sorted(list(set(lbls)))
        target_names = [str(class_le.classes_[i]) for i in unique_labels] if class_le else ['H', 'M', 'L']

        report_dt = format_report_for_template(classification_report(lbls_test, pred_dt, labels=unique_labels, target_names=target_names, output_dict=True, zero_division=0))
        report_rf = format_report_for_template(classification_report(lbls_test, pred_rf, labels=unique_labels, target_names=target_names, output_dict=True, zero_division=0))
        report_pc = format_report_for_template(classification_report(lbls_test, pred_pc, labels=unique_labels, target_names=target_names, output_dict=True, zero_division=0))
        report_lr = format_report_for_template(classification_report(lbls_test, pred_lr, labels=unique_labels, target_names=target_names, output_dict=True, zero_division=0))
        report_nn = format_report_for_template(classification_report(lbls_test, pred_nn, labels=unique_labels, target_names=target_names, output_dict=True, zero_division=0))

        models_dict = {
            "dt": {
                "name": "Decision Tree Classifier",
                "model": model_dt,
                "accuracy": round(acc_dt * 100, 2),
                "report": report_dt,
                "badge": "Tree-based"
            },
            "rf": {
                "name": "Random Forest Classifier",
                "model": model_rf,
                "accuracy": round(acc_rf * 100, 2),
                "report": report_rf,
                "badge": "Ensemble (Top Performer)"
            },
            "pc": {
                "name": "Linear Perceptron",
                "model": model_pc,
                "accuracy": round(acc_pc * 100, 2),
                "report": report_pc,
                "badge": "Linear Model"
            },
            "lr": {
                "name": "Logistic Regression",
                "model": model_lr,
                "accuracy": round(acc_lr * 100, 2),
                "report": report_lr,
                "badge": "Probabilistic Linear"
            },
            "nn": {
                "name": "Neural Network (MLP Classifier)",
                "model": model_nn,
                "accuracy": round(acc_nn * 100, 2),
                "report": report_nn,
                "badge": "Deep Learning"
            }
        }

        _MODELS_CACHE = {
            "models": models_dict,
            "label_encoders": label_encoders,
            "target_names": target_names,
            "test_size": len(feats_test),
            "train_size": len(feats_train),
        }

        return _MODELS_CACHE


def decode_prediction(pred_val: Any, class_le: Optional[LabelEncoder] = None) -> str:
    """Maps encoded integer predictions back to readable labels ('H', 'M', 'L')."""
    if class_le is not None:
        try:
            return str(class_le.inverse_transform([int(pred_val)])[0])
        except Exception:
            pass
    mapping = {0: "H", 1: "M", 2: "L"}
    return mapping.get(int(pred_val), str(pred_val))


def predict_single_student(
    raised_hands: int,
    visited_resources: int,
    discussions: int,
    absence_days: str
) -> Dict[str, Any]:
    """
    Executes student performance class inference across all 5 trained models and calculates
    an ensemble consensus prediction, confidence rating, risk assessment, and recommendations.
    
    Args:
        raised_hands: Hand-raising count [0-100]
        visited_resources: Online resource visits [0-100]
        discussions: Forum discussions participation [0-100]
        absence_days: 'Under-7' or 'Above-7'
    
    Returns:
        dict: Complete prediction report with inputs, individual model votes, consensus, and action items.
    """
    cache = train_models()
    models = cache["models"]
    class_le = cache["label_encoders"].get("Class")
    absence_le = cache["label_encoders"].get("StudentAbsenceDays")

    # Encode absence string safely
    absence_str = str(absence_days).strip()
    if absence_le is not None:
        try:
            absc_encoded = float(absence_le.transform([absence_str])[0])
        except Exception:
            absc_encoded = 1.0 if absence_str.lower() in ["under-7", "under 7", "1", "true"] else 0.0
    else:
        absc_encoded = 1.0 if absence_str.lower() in ["under-7", "under 7", "1", "true"] else 0.0

    # Bounds validation
    r_h = float(max(0, min(100, int(raised_hands))))
    v_r = float(max(0, min(100, int(visited_resources))))
    d_c = float(max(0, min(100, int(discussions))))

    input_arr = np.array([[r_h, v_r, d_c, absc_encoded]], dtype=np.float64)

    results = {}
    votes = {"H": 0, "M": 0, "L": 0}

    for key, item in models.items():
        m = item["model"]
        pred_raw = m.predict(input_arr)[0]
        pred_label = decode_prediction(pred_raw, class_le)
        votes[pred_label] = votes.get(pred_label, 0) + 1

        # Class probabilities if available
        prob_dict = {}
        if hasattr(m, "predict_proba"):
            try:
                probs = m.predict_proba(input_arr)[0]
                classes = m.classes_
                for c, p in zip(classes, probs):
                    c_label = decode_prediction(c, class_le)
                    prob_dict[c_label] = round(float(p) * 100, 1)
            except Exception:
                prob_dict = {}

        results[key] = {
            "name": item["name"],
            "prediction": pred_label,
            "badge": item["badge"],
            "accuracy": item["accuracy"],
            "probabilities": prob_dict
        }

    # Consensus prediction
    consensus = max(votes, key=votes.get)
    agreement_percent = round((votes[consensus] / len(models)) * 100, 0)

    # Risk level & recommendations from centralized config
    profile = RISK_PROFILES.get(consensus, RISK_PROFILES["M"])

    return {
        "inputs": {
            "raised_hands": int(r_h),
            "visited_resources": int(v_r),
            "discussions": int(d_c),
            "absence_days": absence_str
        },
        "consensus": consensus,
        "agreement_percent": int(agreement_percent),
        "risk_level": profile["risk_level"],
        "recommendation": profile["recommendation"],
        "status_color": profile["status_color"],
        "votes": votes,
        "models": results
    }


def clear_models_cache() -> None:
    """Invalidates the in-memory ML models cache."""
    global _MODELS_CACHE
    with _ML_LOCK:
        _MODELS_CACHE = None
