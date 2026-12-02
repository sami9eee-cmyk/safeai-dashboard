import json
import tempfile
from pathlib import Path

from django.test import SimpleTestCase

from .data import load_usage


class LoadUsageTests(SimpleTestCase):
    def test_normalizes_deduplicates_and_masks_invalid_cost(self):
        records = [
            {"date": "2026-10-12", "service": "payments-api", "region": "ap-south-1", "requests": 10, "errors": 1, "p95_ms": None, "cost_usd": 2.0},
            {"date": "2026-10-12", "service": "payments-api", "region": "ap-south-1", "requests": 10, "errors": 1, "p95_ms": None, "cost_usd": 2.0},
            {"date": "2026-10-13", "service": "AUTH-API", "region": "ap-south-1", "requests": 10, "errors": 1, "p95_ms": 50, "cost_usd": -1.0},
        ]
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "data.json"
            file.write_text(json.dumps(records), encoding="utf-8")
            result = load_usage(file)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[1]["service"], "auth-api")
        self.assertIsNone(result[1]["cost_usd"])
        self.assertIsNone(result[0]["p95_ms"])
