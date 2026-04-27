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

    def test_unknown_route(self) -> None:
        status_code, payload = build_response("POST", "/unknown", b"{}")

        self.assertEqual(status_code, 404)
        self.assertEqual(payload["error"], "not_found")

    def test_register_creates_user_with_hash_and_token(self) -> None:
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

    def test_register_rejects_duplicate_email(self) -> None:
        first_body = json.dumps(
            {"email": "test@example.com", "password": "s3cret-password"}
        ).encode("utf-8")

        first_status, _ = build_response("POST", "/register", first_body)
        second_status, second_payload = build_response("POST", "/register", first_body)

        self.assertEqual(first_status, 201)
        self.assertEqual(second_status, 409)
        self.assertEqual(second_payload["error"], "user_exists")

    def test_register_requires_valid_json_and_fields(self) -> None:
        invalid_json_status, invalid_json_payload = build_response(
            "POST",
            "/register",
            b"{",
        )
        invalid_email_status, invalid_email_payload = build_response(
            "POST",
            "/register",
            json.dumps({"email": "invalid", "password": "s3cret-password"}).encode(
                "utf-8"
            ),
        )

        self.assertEqual(invalid_json_status, 400)
        self.assertEqual(invalid_json_payload["error"], "invalid_request")
        self.assertEqual(invalid_email_status, 400)
        self.assertEqual(invalid_email_payload["error"], "invalid_request")


if __name__ == "__main__":
    unittest.main()
