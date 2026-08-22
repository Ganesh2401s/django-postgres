import io
import base64
import os
import shutil
import threading
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for server environments
import matplotlib.pyplot as plt
import seaborn as sb
from sklearn.preprocessing import LabelEncoder
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import Perceptron, LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import classification_report, accuracy_score

warnings.filterwarnings('ignore')

# Re-entrant thread lock for model training / caching safety
_LOCK = threading.RLock()
_MODELS_CACHE = None
_DATASET_CACHE = None

GRADE_MAP = {
    "G-01": 1, "G-02": 2, "G-03": 3, "G-04": 4, "G-05": 5, "G-06": 6,
    "G-07": 7, "G-08": 8, "G-09": 9, "G-10": 10, "G-11": 11, "G-12": 12
}

CLASS_LABEL_NAMES = {
    0: "H (High)",
    1: "M (Medium)",
    2: "L (Low)"
}

CLASS_COLOR_MAP = {
    "H": "#10B981",  # Green
    "M": "#F59E0B",  # Amber
    "L": "#EF4444"   # Red
}

def get_data_filepath() -> Path:
    """Finds the dataset file (AI-data.csv or AI-Data.csv) across multiple possible paths."""
    base_dir = Path(__file__).resolve().parent.parent.parent
    possible_dirs = [
        base_dir,
        base_dir / "my_project",
        base_dir.parent,
        Path.cwd(),
        Path(__file__).resolve().parent,
    ]
    possible_names = ["AI-data.csv", "AI-Data.csv", "ai-data.csv"]
    
    for d in possible_dirs:
        for name in possible_names:
            candidate = d / name
            if candidate.exists() and candidate.is_file():
                return candidate
                
    # Fallback to local file in apps/web_app
    return Path(__file__).resolve().parent / "AI-data.csv"

def load_dataset() -> pd.DataFrame:
    """Loads raw dataset safely."""
    global _DATASET_CACHE
    with _LOCK:
        if _DATASET_CACHE is not None:
            return _DATASET_CACHE.copy()
            
        filepath = get_data_filepath()
        if not filepath.exists():
            raise FileNotFoundError(f"Dataset file not found at {filepath}")
        _DATASET_CACHE = pd.read_csv(filepath)
        return _DATASET_CACHE.copy()

def get_dataset_summary():
    """Returns summary statistics and high-level dataset metrics."""
    df = load_dataset()
    total_students = len(df)
    class_counts = df['Class'].value_counts().to_dict() if 'Class' in df.columns else {}
    gender_counts = df['gender'].value_counts().to_dict() if 'gender' in df.columns else {}
    stages = df['StageID'].dropna().unique().tolist() if 'StageID' in df.columns else []
    topics = df['Topic'].dropna().unique().tolist() if 'Topic' in df.columns else []
    
    avg_raised = round(float(df['raisedhands'].mean()), 1) if 'raisedhands' in df.columns else 0
    avg_resources = round(float(df['VisITedResources'].mean()), 1) if 'VisITedResources' in df.columns else 0
    avg_discussions = round(float(df['Discussion'].mean()), 1) if 'Discussion' in df.columns else 0
    
    # At risk rate: proportion of 'L' class students
    low_count = class_counts.get('L', 0)
    at_risk_rate = round((low_count / total_students * 100), 1) if total_students > 0 else 0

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

def format_report_for_template(report_dict):
    """
    Sanitizes classification_report dictionary so keys like 'macro avg', 'weighted avg',
    and 'f1-score' are accessible in Django template syntax (e.g. macro_avg.f1_score).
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

def train_models(force_retrain=False):
    """
    Trains 5 machine learning models according to student_analysis.py:
    1. Decision Tree Classifier
    2. Random Forest Classifier
    3. Perceptron
    4. Logistic Regression
    5. MLP Classifier (Neural Network)
    """
    global _MODELS_CACHE
    with _LOCK:
        if _MODELS_CACHE is not None and not force_retrain:
            return _MODELS_CACHE

        df = load_dataset()
        df_clean = df.copy()
        
        # Drop irrelevant columns as in student_analysis.py
        cols_to_drop = [
            "gender", "StageID", "GradeID", "NationalITy", "PlaceofBirth",
            "SectionID", "Topic", "Semester", "Relation",
            "ParentschoolSatisfaction", "ParentAnsweringSurvey", "AnnouncementsView"
        ]
        for col in cols_to_drop:
            if col in df_clean.columns:
                df_clean = df_clean.drop(col, axis=1)

        # Encode categorical features like StudentAbsenceDays and Class across all pandas versions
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

        # Shuffle with fixed seed for reproducibility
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

        # 5. MLP Neural Network (Optimized iteration count for responsive web server performance)
        model_nn = MLPClassifier(hidden_layer_sizes=(32,), activation="logistic", max_iter=150, random_state=42)
        model_nn.fit(feats_train, lbls_train)
        pred_nn = model_nn.predict(feats_test)
        acc_nn = accuracy_score(lbls_test, pred_nn)

        # Get class names from encoder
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

def decode_prediction(pred_val, class_le=None):
    """Maps encoded class prediction to High (H), Medium (M), Low (L)."""
    if class_le is not None:
        try:
            return str(class_le.inverse_transform([int(pred_val)])[0])
        except Exception:
            pass
    mapping = {0: "H", 1: "M", 2: "L"}
    return mapping.get(int(pred_val), str(pred_val))

def predict_single_student(raised_hands: int, visited_resources: int, discussions: int, absence_days: str):
    """
    Predicts student performance class using all 5 models.
    absence_days: 'Under-7' or 'Above-7'
    """
    cache = train_models()
    models = cache["models"]
    class_le = cache["label_encoders"].get("Class")
    absence_le = cache["label_encoders"].get("StudentAbsenceDays")

    # Encode absence days safely
    absence_str = str(absence_days).strip()
    if absence_le is not None:
        try:
            absc_encoded = float(absence_le.transform([absence_str])[0])
        except Exception:
            absc_encoded = 1.0 if absence_str.lower() in ["under-7", "under 7", "1", "true"] else 0.0
    else:
        absc_encoded = 1.0 if absence_str.lower() in ["under-7", "under 7", "1", "true"] else 0.0

    # Clamp numeric values to valid [0, 100] range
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
        
        # Probabilities if supported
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

    # Risk level & recommendations
    if consensus == "H":
        risk_level = "Low Risk (High Performer)"
        recommendation = "Student demonstrates strong engagement. Encourage advanced project opportunities and peer leadership."
        status_color = "emerald"
    elif consensus == "M":
        risk_level = "Moderate Risk (Average Performer)"
        recommendation = "Student is performing steadily. Increased resource visits and class discussion could elevate to top tier."
        status_color = "amber"
    else:
        risk_level = "High Risk (Critical Academic Attention)"
        recommendation = "Low engagement metrics detected. Recommend early academic counseling, attendance monitoring, and tailored support."
        status_color = "rose"

    return {
        "inputs": {
            "raised_hands": int(r_h),
            "visited_resources": int(v_r),
            "discussions": int(d_c),
            "absence_days": absence_str
        },
        "consensus": consensus,
        "agreement_percent": int(agreement_percent),
        "risk_level": risk_level,
        "recommendation": recommendation,
        "status_color": status_color,
        "votes": votes,
        "models": results
    }

def generate_eda_chart(chart_type: str) -> str:
    """
    Generates high-resolution Seaborn plot according to the 9 visual graph types in student_analysis.py.
    Thread-safe and leak-free. Returns base64 data URI string.
    """
    df = load_dataset()
    
    # Thread-safe explicit figure and axes creation
    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=120)
    
    palette = {"L": "#EF4444", "M": "#F59E0B", "H": "#10B981"}
    hue_order = ['L', 'M', 'H']

    if chart_type == "class_count":
        sb.countplot(x='Class', data=df, order=['L', 'M', 'H'], palette=palette, ax=ax)
        ax.set_title("Student Marks Class Distribution (Count)", fontsize=14, fontweight="bold", pad=15)
        ax.set_xlabel("Academic Performance Class (L: Low, M: Medium, H: High)", fontsize=11, labelpad=10)
        ax.set_ylabel("Number of Students", fontsize=11, labelpad=10)

    elif chart_type == "semester":
        sb.countplot(x='Semester', hue='Class', data=df, hue_order=hue_order, palette=palette, ax=ax)
        ax.set_title("Performance Class Distribution by Semester (First vs Second)", fontsize=14, fontweight="bold", pad=15)
        ax.set_xlabel("Semester (F: Fall / First, S: Spring / Second)", fontsize=11, labelpad=10)
        ax.set_ylabel("Student Count", fontsize=11, labelpad=10)

    elif chart_type == "gender":
        sb.countplot(x='gender', hue='Class', data=df, order=['M', 'F'], hue_order=hue_order, palette=palette, ax=ax)
        ax.set_title("Performance Class Distribution by Gender", fontsize=14, fontweight="bold", pad=15)
        ax.set_xlabel("Gender (M: Male, F: Female)", fontsize=11, labelpad=10)
        ax.set_ylabel("Student Count", fontsize=11, labelpad=10)

    elif chart_type == "nationality":
        sb.countplot(x='NationalITy', hue='Class', data=df, hue_order=hue_order, palette=palette, ax=ax)
        ax.set_title("Performance Class Distribution by Nationality", fontsize=14, fontweight="bold", pad=15)
        ax.set_xlabel("Nationality", fontsize=11, labelpad=10)
        ax.set_ylabel("Student Count", fontsize=11, labelpad=10)
        ax.tick_params(axis='x', rotation=45)

    elif chart_type == "grade":
        order = ['G-02', 'G-04', 'G-05', 'G-06', 'G-07', 'G-08', 'G-09', 'G-10', 'G-11', 'G-12']
        existing_grades = [g for g in order if g in df['GradeID'].values]
        sb.countplot(x='GradeID', hue='Class', data=df, order=existing_grades, hue_order=hue_order, palette=palette, ax=ax)
        ax.set_title("Performance Class Distribution by Grade Level", fontsize=14, fontweight="bold", pad=15)
        ax.set_xlabel("Grade Level", fontsize=11, labelpad=10)
        ax.set_ylabel("Student Count", fontsize=11, labelpad=10)

    elif chart_type == "section":
        sb.countplot(x='SectionID', hue='Class', data=df, hue_order=hue_order, palette=palette, ax=ax)
        ax.set_title("Performance Class Distribution by Section ID", fontsize=14, fontweight="bold", pad=15)
        ax.set_xlabel("Section (Classroom Group)", fontsize=11, labelpad=10)
        ax.set_ylabel("Student Count", fontsize=11, labelpad=10)

    elif chart_type == "topic":
        sb.countplot(x='Topic', hue='Class', data=df, hue_order=hue_order, palette=palette, ax=ax)
        ax.set_title("Performance Class Distribution by Course Subject Topic", fontsize=14, fontweight="bold", pad=15)
        ax.set_xlabel("Course Topic", fontsize=11, labelpad=10)
        ax.set_ylabel("Student Count", fontsize=11, labelpad=10)
        ax.tick_params(axis='x', rotation=45)

    elif chart_type == "stage":
        sb.countplot(x='StageID', hue='Class', data=df, hue_order=hue_order, palette=palette, ax=ax)
        ax.set_title("Performance Class Distribution by School Stage", fontsize=14, fontweight="bold", pad=15)
        ax.set_xlabel("Educational Stage (Lower Level, Middle School, High School)", fontsize=11, labelpad=10)
        ax.set_ylabel("Student Count", fontsize=11, labelpad=10)

    elif chart_type == "absent_days":
        sb.countplot(x='StudentAbsenceDays', hue='Class', data=df, hue_order=hue_order, palette=palette, ax=ax)
        ax.set_title("Performance Class Distribution by Absence Days (Under-7 vs Above-7)", fontsize=14, fontweight="bold", pad=15)
        ax.set_xlabel("Absence Days Band", fontsize=11, labelpad=10)
        ax.set_ylabel("Student Count", fontsize=11, labelpad=10)

    elif chart_type == "correlation":
        numeric_cols = ['raisedhands', 'VisITedResources', 'AnnouncementsView', 'Discussion']
        corr = df[numeric_cols].corr()
        sb.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f", vmin=-1, vmax=1, ax=ax)
        ax.set_title("Engagement Features Correlation Matrix", fontsize=14, fontweight="bold", pad=15)

    else:
        sb.countplot(x='Class', data=df, order=['L', 'M', 'H'], palette=palette, ax=ax)
        ax.set_title("Student Marks Class Distribution", fontsize=14, fontweight="bold", pad=15)

    fig.tight_layout()
    buffer = io.BytesIO()
    fig.savefig(buffer, format='png', bbox_inches='tight')
    plt.close(fig)  # Close specific figure to free memory cleanly
    buffer.seek(0)
    encoded = base64.b64encode(buffer.read()).decode('utf-8')
    return f"data:image/png;base64,{encoded}"
