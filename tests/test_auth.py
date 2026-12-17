import os
import unittest
from unittest.mock import patch
from fastapi import HTTPException
from types import SimpleNamespace
from src.fraud_detection.api.auth import hash_password, verify_password, create_access_token, decode_access_token, require_admin, require_analyst, auth_is_required
class AuthenticationPrimitiveTests(unittest.TestCase):
    def test_password_hash_round_trip_and_wrong_password(self):
        encoded = hash_password("correct horse battery staple")
        self.assertTrue(verify_password("correct horse battery staple", encoded))
        self.assertFalse(verify_password("incorrect password", encoded))
        self.assertNotEqual(encoded, "correct horse battery staple")
    def test_password_policy_rejects_short_password(self):
        with self.assertRaises(ValueError): hash_password("short")
    def test_access_token_contains_expected_claims(self):
        user = SimpleNamespace(id="user-123", email="analyst@example.com", role="ANALYST")
        claims = decode_access_token(create_access_token(user))
        self.assertEqual(claims["sub"], "user-123")
        self.assertEqual(claims["role"], "ANALYST")
        self.assertGreater(claims["exp"], claims["iat"])
    def test_viewer_cannot_use_admin_or_analyst_permissions(self):
        viewer = SimpleNamespace(id="viewer-1", email="viewer@example.com", role="VIEWER")
        with patch.dict(os.environ, {"FRAUD_AUTH_REQUIRED": "true"}):
            with self.assertRaises(HTTPException) as admin_error:
                require_admin(viewer)
            with self.assertRaises(HTTPException) as analyst_error:
                require_analyst(viewer)
        self.assertEqual(admin_error.exception.status_code, 403)
        self.assertEqual(analyst_error.exception.status_code, 403)

    def test_analyst_can_access_analyst_permission_but_not_admin(self):
        analyst = SimpleNamespace(id="analyst-1", email="analyst@example.com", role="ANALYST")
        with patch.dict(os.environ, {"FRAUD_AUTH_REQUIRED": "true"}):
            self.assertIs(require_analyst(analyst), analyst)
            with self.assertRaises(HTTPException) as error:
                require_admin(analyst)
        self.assertEqual(error.exception.status_code, 403)

    def test_production_cannot_disable_auth_with_environment_override(self):
        with patch.dict(os.environ, {"FRAUD_ENV": "production", "FRAUD_AUTH_REQUIRED": "false"}):
            self.assertTrue(auth_is_required())

    def test_development_can_explicitly_disable_auth(self):
        with patch.dict(os.environ, {"FRAUD_ENV": "development", "FRAUD_AUTH_REQUIRED": "false"}):
            self.assertFalse(auth_is_required())

    def test_tampered_access_token_is_rejected(self):
        user = SimpleNamespace(id="user-123", email="analyst@example.com", role="ANALYST")
        token = create_access_token(user)
        with self.assertRaises(Exception): decode_access_token(token + "tampered")
if __name__ == "__main__": unittest.main()
