import sys
import os
import json
import time
import unittest
from unittest.mock import MagicMock

import importlib.util

SUBMIT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "lambda", "submit"))
sys.path.insert(0, SUBMIT_DIR)
_spec = importlib.util.spec_from_file_location("submit_lambda_function", os.path.join(SUBMIT_DIR, "lambda_function.py"))
lambda_function = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lambda_function)


class TestLambdaSubmit(unittest.TestCase):
    def setUp(self):
        self.mock_sub_table = MagicMock()
        self.mock_rate_table = MagicMock()
        self.mock_rate_table.update_item.return_value = {"Attributes": {"count": 1}}
        self.mock_sns = MagicMock()

    def test_valid_flow_saves_db_and_publishes_sns(self):
        now_ts = int(time.time())
        event = {
            "httpMethod": "POST",
            "requestContext": {"identity": {"sourceIp": "203.0.113.5"}},
            "body": json.dumps({
                "formId": "contact-week2",
                "name": "Huynh Trieu Phu",
                "email": "24110046@student.hcmute.edu.vn",
                "message": "Kiem thu luong gui form hop le len Lambda.",
                "website_hp": "",
                "formLoadedAt": now_ts - 8
            })
        }
        res = lambda_function.lambda_handler(
            event, None,
            sub_table=self.mock_sub_table,
            rate_table=self.mock_rate_table,
            sns_client=self.mock_sns
        )
        self.assertEqual(res["statusCode"], 200)
        self.mock_sub_table.put_item.assert_called_once()
        self.mock_sns.publish.assert_called_once()

    def test_spam_flow_saves_db_without_sns(self):
        now_ts = int(time.time())
        event = {
            "httpMethod": "POST",
            "requestContext": {"identity": {"sourceIp": "203.0.113.99"}},
            "body": json.dumps({
                "formId": "contact-week2",
                "name": "Bot Spammer",
                "email": "bot@tempmail.com",
                "message": "FREE MONEY CRYPTO http://spam.test",
                "website_hp": "filled-by-bot",
                "formLoadedAt": now_ts - 8
            })
        }
        res = lambda_function.lambda_handler(
            event, None,
            sub_table=self.mock_sub_table,
            rate_table=self.mock_rate_table,
            sns_client=self.mock_sns
        )
        self.assertEqual(res["statusCode"], 400)
        self.mock_sub_table.put_item.assert_called_once()
        self.mock_sns.publish.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
