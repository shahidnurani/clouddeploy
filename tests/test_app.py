"""Automated test suite for CloudDeploy Flask app and AWS CloudFormation template."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app import create_app
from config import Config


class CloudDeployTestCase(unittest.TestCase):
    """Verify routes, validation, static assets, error handling, and IaC config."""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        submissions_path = Path(self.temp_dir.name) / "test_submissions.json"

        class TestConfig(Config):
            TESTING = True
            SUBMISSIONS_FILE = submissions_path

        self.submissions_path = submissions_path
        self.app = create_app(TestConfig)
        self.client = self.app.test_client()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_homepage_loads_with_all_sections(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)

        expected_phrases = [
            "CloudDeploy",
            "About Cloud Computing",
            "Project Overview",
            "AWS Cloud Architecture",
            "Cloud Infrastructure Specifications",
            "Technology Stack",
            "Key Application Features",
            "Live Deployment Information",
            "Contact &amp; Project Feedback",
            "Running Locally",
        ]
        for phrase in expected_phrases:
            self.assertIn(phrase, html, f"Missing expected section content: {phrase}")

    def test_static_assets_accessible(self) -> None:
        for asset in (
            "/static/css/style.css",
            "/static/js/script.js",
            "/static/images/favicon.svg",
            "/static/images/aws-architecture.svg",
            "/favicon.ico",
        ):
            res = self.client.get(asset)
            self.assertEqual(res.status_code, 200, f"Static asset failed: {asset}")
            res.close()

    def test_health_endpoint(self) -> None:
        res = self.client.get("/health")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIsNotNone(data)
        self.assertEqual(data["status"], "healthy")
        self.assertEqual(data["service"], "CloudDeploy")
        self.assertEqual(data["environment"], "local")
        self.assertFalse(data["is_aws"])
        self.assertIn("uptime_seconds", data)

    def test_api_status_endpoint(self) -> None:
        res = self.client.get("/api/status")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["ok"])
        self.assertIn("runtime", data)
        self.assertEqual(data["runtime"]["mode"], "local")

    def test_contact_validation_rejects_invalid_input(self) -> None:
        res = self.client.post(
            "/api/contact",
            json={
                "name": "A",
                "email": "not-an-email",
                "subject": "Hi",
                "message": "Short",
            },
        )
        self.assertEqual(res.status_code, 400)
        data = res.get_json()
        self.assertFalse(data["ok"])
        self.assertIn("name", data["errors"])
        self.assertIn("email", data["errors"])
        self.assertIn("subject", data["errors"])
        self.assertIn("message", data["errors"])

    def test_contact_valid_submission_persists_record(self) -> None:
        payload = {
            "name": "Riya Verma",
            "email": "riya.verma@college.edu",
            "organization": "ABC Institute of Technology",
            "inquiry_type": "Academic Review",
            "subject": "Cloud Practical Verification",
            "message": "Verifying that the CloudDeploy Flask contact endpoint validates and saves submissions.",
        }
        res = self.client.post("/api/contact", json=payload)
        self.assertEqual(res.status_code, 201)
        data = res.get_json()
        self.assertTrue(data["ok"])
        self.assertTrue(data["submission_id"].startswith("CD-"))

        saved = json.loads(self.submissions_path.read_text(encoding="utf-8"))
        self.assertEqual(len(saved), 1)
        self.assertEqual(saved[0]["email"], "riya.verma@college.edu")
        self.assertEqual(saved[0]["id"], data["submission_id"])

    def test_error_handlers(self) -> None:
        page_404 = self.client.get("/does-not-exist")
        self.assertEqual(page_404.status_code, 404)
        self.assertIn("Route Not Found", page_404.get_data(as_text=True))

        api_404 = self.client.get("/api/does-not-exist")
        self.assertEqual(api_404.status_code, 404)
        self.assertFalse(api_404.get_json()["ok"])

        api_405 = self.client.get("/api/contact")
        self.assertEqual(api_405.status_code, 405)
        self.assertFalse(api_405.get_json()["ok"])

    def test_cloudformation_template_and_diagram_exist(self) -> None:
        cf_path = PROJECT_ROOT / "infrastructure" / "cloudformation.yaml"
        self.assertTrue(cf_path.exists())
        cf_text = cf_path.read_text(encoding="utf-8")

        for required_resource in (
            "AWS::EC2::VPC",
            "AWS::EC2::Subnet",
            "AWS::EC2::InternetGateway",
            "AWS::EC2::VPCGatewayAttachment",
            "AWS::EC2::RouteTable",
            "AWS::EC2::Route",
            "0.0.0.0/0",
            "AWS::EC2::SecurityGroup",
            "AWS::EC2::Instance",
            "AllowedSSHLocation",
        ):
            self.assertIn(required_resource, cf_text)

        svg_path = PROJECT_ROOT / "diagrams" / "aws-architecture.svg"
        self.assertTrue(svg_path.exists())
        svg_text = svg_path.read_text(encoding="utf-8")
        for label in ("USER", "INTERNET GATEWAY", "AWS VPC", "PUBLIC SUBNET", "SECURITY GROUP", "EC2 INSTANCE", "GUNICORN", "FLASK WEB APPLICATION"):
            self.assertIn(label, svg_text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
