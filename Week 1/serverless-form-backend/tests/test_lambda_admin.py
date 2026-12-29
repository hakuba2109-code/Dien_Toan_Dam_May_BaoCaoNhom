import json
import os
import sys
import unittest
from decimal import Decimal
from unittest.mock import MagicMock

import importlib.util

ADMIN_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "lambda", "admin"))
sys.path.insert(0, ADMIN_DIR)
_spec = importlib.util.spec_from_file_location("admin_lambda_function", os.path.join(ADMIN_DIR, "lambda_function.py"))
lambda_function = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lambda_function)


class TestLambdaAdmin(unittest.TestCase):
    def setUp(self):
        self.mock_table = MagicMock()
        self.sample_items = [
            {
                "formId": "contact-week2",
                "id": "aaa111",
                "createdAt": "2026-12-16T10:00:00Z",
                "name": "Nguyen Van A",
                "email": "a@example.com",
                "message": "Tin nhan hop le",
                "status": "valid",
                "reason": "ok",
                "score": Decimal("0"),
                "ipHash": "hash1",
                "userAgent": "Mozilla",
            },
            {
                "formId": "contact-week2",
                "id": "bbb222",
                "createdAt": "2026-12-16T10:05:00Z",
                "name": "Bot",
                "email": "bot@tempmail.com",
                "message": "FREE MONEY",
                "status": "spam",
                "reason": "honeypot",
                "score": Decimal("100"),
                "ipHash": "hash2",
                "userAgent": "curl",
            },
        ]
        self.mock_table.scan.return_value = {"Items": self.sample_items}

    def test_get_all_submissions(self):
        event = {"httpMethod": "GET", "path": "/admin/submissions", "queryStringParameters": None}
        res = lambda_function.lambda_handler(event, None, sub_table=self.mock_table)
        self.assertEqual(res["statusCode"], 200)
        body = json.loads(res["body"])
        self.assertEqual(body["summary"]["total"], 2)
        self.assertEqual(body["summary"]["valid"], 1)
        self.assertEqual(body["summary"]["spam"], 1)

    def test_filter_spam_only(self):
        event = {"httpMethod": "GET", "path": "/admin/submissions", "queryStringParameters": {"status": "spam"}}
        res = lambda_function.lambda_handler(event, None, sub_table=self.mock_table)
        body = json.loads(res["body"])
        self.assertEqual(body["summary"]["total"], 1)
        self.assertEqual(body["items"][0]["reason"], "honeypot")

    def test_export_csv(self):
        event = {"httpMethod": "GET", "path": "/admin/export", "queryStringParameters": {"status": "all"}}
        res = lambda_function.lambda_handler(event, None, sub_table=self.mock_table)
        self.assertEqual(res["statusCode"], 200)
        self.assertIn("text/csv", res["headers"]["Content-Type"])
        self.assertIn("Nguyen Van A", res["body"])
        self.assertIn("honeypot", res["body"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
