import json
# pyrefly: ignore [missing-import]
from django.test import TestCase, Client
# pyrefly: ignore [missing-import]
from apps.web_app.ml_engine import (
    load_dataset,
    train_models,
    predict_single_student,
    generate_eda_chart,
    get_dataset_summary
)

class MLEngineTests(TestCase):
    def test_dataset_loads(self):
        df = load_dataset()
        self.assertGreater(len(df), 0)
        self.assertIn("Class", df.columns)
        self.assertIn("raisedhands", df.columns)

    def test_dataset_summary(self):
        summary = get_dataset_summary()
        self.assertGreater(summary["total_students"], 0)
        self.assertIn("class_counts", summary)

    def test_train_models(self):
        cache = train_models()
        self.assertIn("models", cache)
        models = cache["models"]
        expected_keys = ["dt", "rf", "pc", "lr", "nn"]
        for k in expected_keys:
            self.assertIn(k, models)
            self.assertGreater(models[k]["accuracy"], 0)

    def test_predict_single_student(self):
        # High performer test
        pred_high = predict_single_student(85, 90, 80, "Under-7")
        self.assertIn(pred_high["consensus"], ["H", "M", "L"])
        self.assertEqual(len(pred_high["models"]), 5)

        # Low performer test
        pred_low = predict_single_student(5, 5, 5, "Above-7")
        self.assertIn(pred_low["consensus"], ["H", "M", "L"])
        self.assertEqual(len(pred_low["models"]), 5)

    def test_generate_eda_charts(self):
        charts = ["class_count", "semester", "gender", "absent_days"]
        for c in charts:
            uri = generate_eda_chart(c)
            self.assertTrue(uri.startswith("data:image/png;base64,"))

class ViewsTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_dashboard_view(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "EduPredict ML")

    def test_predict_view_get(self):
        response = self.client.get("/predict/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Student Performance Predictor")

    def test_predict_view_post(self):
        response = self.client.post("/predict/", {
            "raised_hands": 75,
            "visited_resources": 80,
            "discussions": 60,
            "absence_days": "Under-7"
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ensemble Consensus")

    def test_analysis_view(self):
        response = self.client.get("/analysis/?chart=gender")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Exploratory Visualizations Studio")

    def test_models_view(self):
        response = self.client.get("/models/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Machine Learning Classifiers Benchmark")

    def test_dataset_view(self):
        response = self.client.get("/dataset/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Dataset Explorer")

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
