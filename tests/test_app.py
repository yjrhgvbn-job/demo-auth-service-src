import json
import unittest

from app import build_response
from validation import parse_registration_request


class BuildResponseTests(unittest.TestCase):
    def test_health_endpoint(self) -> None:
        status_code, payload = build_response("GET", "/health", b"")

        self.assertEqual(status_code, 200)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["service"], "demo-auth-service")

    def test_unknown_route(self) -> None:
        status_code, payload = build_response("POST", "/unknown", b"{}")

        self.assertEqual(status_code, 404)
        self.assertEqual(payload["error"], "not_found")

    def test_register_accepts_valid_request(self) -> None:
        status_code, payload = build_response(
            "POST",
            "/register",
            json.dumps(
                {"email": "  User@Example.COM  ", "password": "correct-horse"}
            ).encode("utf-8"),
        )

        self.assertEqual(status_code, 200)
        self.assertEqual(payload, {"status": "validated", "email": "user@example.com"})

    def test_register_rejects_invalid_json(self) -> None:
        status_code, payload = build_response("POST", "/register", b"{")

        self.assertEqual(status_code, 400)
        self.assertEqual(payload["error"], "invalid_request")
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

    def test_register_rejects_missing_email(self) -> None:
        status_code, payload = build_response(
            "POST",
            "/register",
            json.dumps({"password": "correct-horse"}).encode("utf-8"),
        )

        self.assertEqual(status_code, 400)
        self.assertEqual(payload["details"][0]["field"], "email")
        self.assertEqual(payload["details"][0]["code"], "required")

    def test_register_rejects_missing_password(self) -> None:
        status_code, payload = build_response(
            "POST",
            "/register",
            json.dumps({"email": "user@example.com"}).encode("utf-8"),
        )

        self.assertEqual(status_code, 400)
        self.assertEqual(payload["details"][0]["field"], "password")
        self.assertEqual(payload["details"][0]["code"], "required")

    def test_register_rejects_invalid_email_format(self) -> None:
        status_code, payload = build_response(
            "POST",
            "/register",
            json.dumps({"email": "not-an-email", "password": "correct-horse"}).encode(
                "utf-8"
            ),
        )

        self.assertEqual(status_code, 400)
        self.assertEqual(payload["details"][0]["field"], "email")
        self.assertEqual(payload["details"][0]["code"], "invalid_format")

    def test_register_rejects_short_password(self) -> None:
        status_code, payload = build_response(
            "POST",
            "/register",
            json.dumps({"email": "user@example.com", "password": "short"}).encode(
                "utf-8"
            ),
        )

        self.assertEqual(status_code, 400)
        self.assertEqual(payload["details"][0]["field"], "password")
        self.assertEqual(payload["details"][0]["code"], "too_short")


class RegistrationValidationTests(unittest.TestCase):
    def test_parse_registration_request_normalizes_email(self) -> None:
        request, validation_error = parse_registration_request(
            json.dumps(
                {"email": "  User@Example.COM  ", "password": "correct-horse"}
            ).encode("utf-8")
        )

        self.assertIsNone(validation_error)
        self.assertIsNotNone(request)
        self.assertEqual(request.email, "user@example.com")
        self.assertEqual(request.password, "correct-horse")


if __name__ == "__main__":
    unittest.main()
