import os
import unittest
from unittest.mock import patch
from src.fraud_detection.database.config import get_database_url
class DatabaseConfigurationTests(unittest.TestCase):
    def test_production_rejects_sqlite(self):
        with patch.dict(os.environ, {"FRAUD_ENV":"production", "FRAUD_DATABASE_URL":"sqlite:///unsafe.db"}, clear=False):
            with self.assertRaisesRegex(RuntimeError, "PostgreSQL"): get_database_url()
    def test_production_normalizes_postgres_and_requires_tls(self):
        with patch.dict(os.environ, {"FRAUD_ENV":"production", "FRAUD_DATABASE_URL":"postgres://user:pass@db.example/fraud"}, clear=False):
            value = get_database_url()
        self.assertTrue(value.startswith("postgresql+psycopg://"))
        self.assertIn("sslmode=require", value)
    def test_explicit_sslmode_is_preserved(self):
        with patch.dict(os.environ, {"FRAUD_ENV":"production", "FRAUD_DATABASE_URL":"postgresql://user:pass@db.example/fraud?sslmode=verify-full"}, clear=False):
            value = get_database_url()
        self.assertIn("sslmode=verify-full", value)
        self.assertNotIn("sslmode=verify-full&sslmode=require", value)
if __name__ == "__main__": unittest.main()
