import sys
import os
import unittest
from unittest.mock import MagicMock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "lambda", "submit")))
import spam_filter


class TestSpamFilter(unittest.TestCase):
    def setUp(self):
        self.mock_table = MagicMock()
        self.mock_table.update_item.return_value = {"Attributes": {"count": 1}}
        self.now = 1734270000

    def test_valid_submission(self):
        payload = {
            "name": "Nguyen Van Test",
            "email": "nguyenvantest@example.com",
            "message": "Xin chao, toi muon hoi thong tin ve khoa hoc.",
            "website_hp": "",
            "formLoadedAt": self.now - 10,
        }
        res = spam_filter.evaluate_submission(payload, "1.2.3.4", now_ts=self.now, rate_table=self.mock_table)
        self.assertFalse(res["is_spam"])
        self.assertEqual(res["status"], "valid")

    def test_honeypot_blocked(self):
        payload = {
            "name": "Bot",
            "email": "bot@example.com",
            "message": "Tin nhan binh thuong",
            "website_hp": "http://bot-filled-this.com",
            "formLoadedAt": self.now - 10,
        }
        res = spam_filter.evaluate_submission(payload, "1.2.3.4", now_ts=self.now, rate_table=self.mock_table)
        self.assertTrue(res["is_spam"])
        self.assertEqual(res["reason"], "honeypot")

    def test_timetrap_blocked(self):
        payload = {
            "name": "Fast Bot",
            "email": "fast@example.com",
            "message": "Gui qua nhanh trong 1 giay",
            "website_hp": "",
            "formLoadedAt": self.now - 1,
        }
        res = spam_filter.evaluate_submission(payload, "1.2.3.4", now_ts=self.now, rate_table=self.mock_table)
        self.assertTrue(res["is_spam"])
        self.assertEqual(res["reason"], "time_trap")

    def test_rate_limit_blocked(self):
        self.mock_table.update_item.return_value = {"Attributes": {"count": 6}}
        payload = {
            "name": "Spammer",
            "email": "spam@example.com",
            "message": "Gui lien tuc qua 5 lan",
            "website_hp": "",
            "formLoadedAt": self.now - 10,
        }
        res = spam_filter.evaluate_submission(payload, "1.2.3.4", now_ts=self.now, rate_table=self.mock_table)
        self.assertTrue(res["is_spam"])
        self.assertEqual(res["status_code"], 429)

    def test_content_score_blocked(self):
        payload = {
            "name": "Promo",
            "email": "promo@tempmail.com",
            "message": "FREE MONEY CRYPTO CLICK HERE http://scam.com",
            "website_hp": "",
            "formLoadedAt": self.now - 10,
        }
        res = spam_filter.evaluate_submission(payload, "1.2.3.4", now_ts=self.now, rate_table=self.mock_table)
        self.assertTrue(res["is_spam"])
        self.assertTrue(res["reason"].startswith("content_score"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
