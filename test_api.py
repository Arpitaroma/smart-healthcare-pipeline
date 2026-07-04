import unittest
import requests

class TestHealthcarePipelineAPI(unittest.TestCase):
    BASE_URL = "http://127.0.0.1:8000"

    def test_backend_home_endpoint(self):
        """Verify the API backend roots up and serves an online signal."""
        response = requests.get(f"{self.BASE_URL}/")
        self.assertEqual(response.status_code, 200)

    def test_database_analytics_endpoint(self):
        """Verify database analytical structures return proper row records."""
        response = requests.get(f"{self.BASE_URL}/analytics")
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.json(), list)

    def test_ml_prediction_evaluation(self):
        """Verify the ML prediction endpoint accepts inputs and evaluates risk fields."""
        payload = {
            "age": 62,
            "bmi": 31.4,
            "systolic_bp": 155,
            "diastolic_bp": 95,
            "is_smoker": 1,
            "is_active": 0
        }
        response = requests.post(f"{self.BASE_URL}/predict", json=payload)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn("high_risk_prediction", data)
        self.assertIn("risk_probability", data)
        self.assertIsInstance(data["risk_probability"], float)

if __name__ == "__main__":
    print("🚀 Running Full-Stack Infrastructure Integration Tests...")
    unittest.main()