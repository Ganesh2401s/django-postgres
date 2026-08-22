"""
Comprehensive test suite for EduPredict ML: covers Services, Models, Views, and REST APIs.
"""
import json
from django.test import TestCase, Client
from apps.web_app.models import Student
from apps.web_app.services.dataset_service import (
    load_dataset,
    get_dataset_summary,
    get_data_filepath,
)
from apps.web_app.services.ml_service import (
    train_models,
    predict_single_student,
    decode_prediction,
)
from apps.web_app.services.visualization_service import (
    generate_eda_chart,
    get_chart_catalog,
)
from apps.web_app.constants import EDA_CHART_CATALOG, GRADE_MAP


class DatasetServiceTests(TestCase):
    """Tests for dataset loading, path resolution, and summary metrics."""

    def test_filepath_resolution(self):
        filepath = get_data_filepath()
        self.assertTrue(filepath.exists())

    def test_dataset_loads(self):
        df = load_dataset()
        self.assertGreater(len(df), 0)
        self.assertIn("Class", df.columns)
        self.assertIn("raisedhands", df.columns)

    def test_dataset_summary(self):
        summary = get_dataset_summary()
        self.assertGreater(summary["total_students"], 0)
        self.assertIn("class_counts", summary)
        self.assertIn("at_risk_rate", summary)
        self.assertIn("avg_raised", summary)


class MLServiceTests(TestCase):
    """Tests for model training, evaluation, and consensus prediction inference."""

    def test_train_models(self):
        cache = train_models()
        self.assertIn("models", cache)
        models = cache["models"]
        expected_keys = ["dt", "rf", "pc", "lr", "nn"]
        for k in expected_keys:
            self.assertIn(k, models)
            self.assertGreater(models[k]["accuracy"], 0)

    def test_predict_single_student_high(self):
        pred = predict_single_student(85, 90, 80, "Under-7")
        self.assertIn(pred["consensus"], ["H", "M", "L"])
        self.assertEqual(len(pred["models"]), 5)
        self.assertIn("risk_level", pred)
        self.assertIn("recommendation", pred)

    def test_predict_single_student_low(self):
        pred = predict_single_student(5, 5, 5, "Above-7")
        self.assertIn(pred["consensus"], ["H", "M", "L"])
        self.assertEqual(len(pred["models"]), 5)

    def test_decode_prediction(self):
        self.assertEqual(decode_prediction(0), "H")
        self.assertEqual(decode_prediction(1), "M")
        self.assertEqual(decode_prediction(2), "L")


class VisualizationServiceTests(TestCase):
    """Tests for EDA chart catalog and high-resolution chart generation."""

    def test_chart_catalog(self):
        catalog = get_chart_catalog()
        self.assertEqual(len(catalog), 10)
        self.assertEqual(catalog, EDA_CHART_CATALOG)

    def test_generate_eda_charts(self):
        test_charts = ["class_count", "semester", "gender", "absent_days", "correlation"]
        for c in test_charts:
            uri = generate_eda_chart(c)
            self.assertTrue(uri.startswith("data:image/png;base64,"))


class StudentModelTests(TestCase):
    """Tests for Student model creation and string representation."""

    def test_student_creation_and_str(self):
        student = Student.objects.create(
            name="John Doe",
            email="john@example.com",
            roll_number="CS101",
            department="Computer Science"
        )
        self.assertEqual(str(student), "John Doe (CS101) - Computer Science")
        self.assertEqual(student.name, "John Doe")


class ViewsTests(TestCase):
    """Tests for web views and REST API controllers."""

    def setUp(self):
        self.client = Client()

    def test_dashboard_view(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "EduPredict ML")

    def test_predict_view_get(self):
        response = self.client.get("/predict/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Predict Performance")

    def test_predict_view_post(self):
        response = self.client.post("/predict/", {
            "raised_hands": 75,
            "visited_resources": 80,
            "discussions": 60,
            "absence_days": "Under-7"
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Consensus")

    def test_analysis_view(self):
        response = self.client.get("/analysis/?chart=gender")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Visualizations")

    def test_models_view(self):
        response = self.client.get("/models/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Models Benchmark")

    def test_dataset_view(self):
        response = self.client.get("/dataset/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Dataset")

    def test_student_view(self):
        response = self.client.get("/student/")
        self.assertEqual(response.status_code, 200)

    def test_api_predict_json(self):
        payload = {
            "raised_hands": 70,
            "visited_resources": 75,
            "discussions": 50,
            "absence_days": "Under-7"
        }
        response = self.client.post(
            "/api/predict/",
            data=json.dumps(payload),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["success"])
        self.assertIn("consensus", data["data"])

    def test_api_models(self):
        response = self.client.get("/api/models/")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["success"])
        self.assertIn("benchmark", data)

    def test_student_api(self):
        response = self.client.get("/api/student/")
        self.assertEqual(response.status_code, 200)
