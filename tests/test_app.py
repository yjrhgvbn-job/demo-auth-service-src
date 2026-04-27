import json
import unittest

from app import build_response
from security import create_token
from storage import clear_users, list_users


class BuildResponseTests(unittest.TestCase):
    def setUp(self) -> None:
        clear_users()

    def test_health_endpoint(self) -> None:
        status_code, payload = build_response("GET", "/health", b"")

        self.assertEqual(status_code, 200)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["service"], "demo-auth-service")

    def test_register_success(self) -> None:
        status_code, payload = build_response(
            "POST",
            "/register",
            json.dumps(
                {"email": "  TeSt@Example.com ", "password": "s3cret-password"}
            ).encode("utf-8"),
        )

        self.assertEqual(status_code, 201)
        self.assertEqual(payload["email"], "test@example.com")
        self.assertEqual(payload["token"], create_token("test@example.com"))

        users = list_users()
        self.assertEqual(len(users), 1)
        self.assertEqual(users[0].email, "test@example.com")
        self.assertNotEqual(users[0].password_hash, "s3cret-password")
        self.assertTrue(users[0].password_hash.startswith("pbkdf2_sha256$"))

    def test_register_rejects_invalid_json(self) -> None:
        status_code, payload = build_response("POST", "/register", b"{")

        self.assertEqual(status_code, 400)
        self.assertEqual(payload["error"], "invalid_json")
        self.assertEqual(
            payload["details"],
            [
                {
                    "field": "body",
                    "code": "invalid_json",
                    "message": "Request body must be valid JSON",
                }
            ],
        )

    def test_register_rejects_invalid_params(self) -> None:
        status_code, payload = build_response(
            "POST",
            "/register",
            json.dumps({"email": "not-an-email", "password": "short"}).encode("utf-8"),
        )

        self.assertEqual(status_code, 422)
        self.assertEqual(payload["error"], "invalid_params")
        self.assertEqual(
            payload["details"],
            [
                {
                    "field": "email",
                    "code": "invalid_format",
                    "message": "email must be a valid email address",
                },
                {
                    "field": "password",
                    "code": "too_short",
                    "message": "password must be at least 8 characters long",
                },
            ],
        )

    def test_register_rejects_duplicate_email(self) -> None:
        body = json.dumps(
            {"email": "test@example.com", "password": "s3cret-password"}
        ).encode("utf-8")

        first_status, _ = build_response("POST", "/register", body)
        second_status, second_payload = build_response("POST", "/register", body)

        self.assertEqual(first_status, 201)
        self.assertEqual(second_status, 409)
        self.assertEqual(second_payload["error"], "user_exists")

    def test_unknown_route(self) -> None:
        status_code, payload = build_response("POST", "/unknown", b"{}")

        self.assertEqual(status_code, 404)
        self.assertEqual(payload["error"], "not_found")


if __name__ == "__main__":
    unittest.main()
