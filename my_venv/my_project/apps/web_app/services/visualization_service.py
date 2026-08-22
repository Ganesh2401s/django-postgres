"""
Visualization service: generates high-resolution Exploratory Data Analysis (EDA) charts via Seaborn.
"""
import io
import base64
from typing import List, Dict
import matplotlib
matplotlib.use('Agg')  # Headless backend for web server environments
import matplotlib.pyplot as plt
import seaborn as sb

from ..constants import EDA_CHART_CATALOG, CLASS_COLOR_MAP
from .dataset_service import load_dataset


def get_chart_catalog() -> List[Dict[str, str]]:
    """Returns the full catalog of available EDA charts."""
    return EDA_CHART_CATALOG


def generate_eda_chart(chart_type: str) -> str:
    """
    Generates a high-resolution Seaborn plot according to the 10 visual graph types in student_analysis.py.
    Thread-safe and leak-free. Returns base64 data URI string for direct template embedding.
    
    Args:
        chart_type: Chart identifier string (e.g., 'class_count', 'gender', 'absent_days', etc.)
        
    Returns:
        str: Base64-encoded image string ('data:image/png;base64,...')
    """
    df = load_dataset()

    # Explicit figure and axes creation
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
    plt.close(fig)  # Free memory cleanly
    buffer.seek(0)
    encoded = base64.b64encode(buffer.read()).decode('utf-8')
    return f"data:image/png;base64,{encoded}"
