import unittest
from types import SimpleNamespace
from src.fraud_detection.api.auth import hash_password, verify_password, create_access_token, decode_access_token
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
    def test_tampered_access_token_is_rejected(self):
        user = SimpleNamespace(id="user-123", email="analyst@example.com", role="ANALYST")
        token = create_access_token(user)
        with self.assertRaises(Exception): decode_access_token(token + "tampered")
if __name__ == "__main__": unittest.main()
