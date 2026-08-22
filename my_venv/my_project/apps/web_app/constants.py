"""
Application-wide constants, mappings, and configuration metadata for EduPredict ML.
"""
from typing import Dict, List, Any

# Grade to numeric order mapping for analysis and sorting
GRADE_MAP: Dict[str, int] = {
    "G-01": 1, "G-02": 2, "G-03": 3, "G-04": 4, "G-05": 5, "G-06": 6,
    "G-07": 7, "G-08": 8, "G-09": 9, "G-10": 10, "G-11": 11, "G-12": 12
}

# Academic class labels and presentation names
CLASS_LABEL_NAMES: Dict[int, str] = {
    0: "H (High)",
    1: "M (Medium)",
    2: "L (Low)"
}

# Standard palette for class visualizations
CLASS_COLOR_MAP: Dict[str, str] = {
    "H": "#10B981",  # Emerald Green (High)
    "M": "#F59E0B",  # Amber Yellow (Medium)
    "L": "#EF4444"   # Crimson Red (Low)
}

# Columns to drop during ML feature extraction (as specified in student_analysis.py)
ML_EXCLUDED_COLUMNS: List[str] = [
    "gender", "StageID", "GradeID", "NationalITy", "PlaceofBirth",
    "SectionID", "Topic", "Semester", "Relation",
    "ParentschoolSatisfaction", "ParentAnsweringSurvey", "AnnouncementsView"
]

# 4 Key predictor feature columns
ML_FEATURE_COLUMNS: List[str] = [
    "raisedhands",
    "VisITedResources",
    "Discussion",
    "StudentAbsenceDays"
]

# Target label column
ML_TARGET_COLUMN: str = "Class"

# Exploratory Data Analysis (EDA) catalog of 10 charts
EDA_CHART_CATALOG: List[Dict[str, str]] = [
    {
        "id": "class_count",
        "name": "1. Marks Class Count",
        "desc": "Overall distribution of Low (L), Medium (M), and High (H) student scores."
    },
    {
        "id": "semester",
        "name": "2. Class by Semester",
        "desc": "Performance comparison across First (Fall) and Second (Spring) semesters."
    },
    {
        "id": "gender",
        "name": "3. Class by Gender",
        "desc": "Academic class breakdown between Male (M) and Female (F) students."
    },
    {
        "id": "nationality",
        "name": "4. Class by Nationality",
        "desc": "Academic score distributions across all student nationalities."
    },
    {
        "id": "grade",
        "name": "5. Class by Grade Level",
        "desc": "Performance breakdown across grades G-02 to G-12."
    },
    {
        "id": "section",
        "name": "6. Class by Section",
        "desc": "Performance distribution across classroom sections (A, B, C)."
    },
    {
        "id": "topic",
        "name": "7. Class by Course Topic",
        "desc": "Academic attainment across diverse subjects and topics."
    },
    {
        "id": "stage",
        "name": "8. Class by Stage",
        "desc": "Performance categorized by Lower Level, Middle School, and High School."
    },
    {
        "id": "absent_days",
        "name": "9. Class by Absence Days",
        "desc": "Impact of attendance (Under-7 vs Above-7 absences) on final grade class."
    },
    {
        "id": "correlation",
        "name": "10. Feature Correlation Heatmap",
        "desc": "Correlation matrix between raised hands, visited resources, announcements, and discussions."
    }
]

# Recommendations and risk profile configurations
RISK_PROFILES: Dict[str, Dict[str, str]] = {
    "H": {
        "risk_level": "Low Risk (High Performer)",
        "recommendation": "Student demonstrates strong engagement. Encourage advanced project opportunities and peer leadership.",
        "status_color": "emerald"
    },
    "M": {
        "risk_level": "Moderate Risk (Average Performer)",
        "recommendation": "Student is performing steadily. Increased resource visits and class discussion could elevate to top tier.",
        "status_color": "amber"
    },
    "L": {
        "risk_level": "High Risk (Critical Academic Attention)",
        "recommendation": "Low engagement metrics detected. Recommend early academic counseling, attendance monitoring, and tailored support.",
        "status_color": "rose"
    }
}
