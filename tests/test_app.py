import unittest
from json import dumps

from app import build_response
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
            dumps({"email": "Test@Example.com", "password": "password123"}).encode("utf-8"),
        )

        self.assertEqual(status_code, 201)
        self.assertEqual(payload["email"], "test@example.com")
        self.assertTrue(payload["token"])

        users = list_users()
        self.assertEqual(len(users), 1)
        self.assertEqual(users[0].email, "test@example.com")
        self.assertNotEqual(users[0].password_hash, "password123")

    def test_register_rejects_invalid_params(self) -> None:
        status_code, payload = build_response(
            "POST",
            "/register",
            dumps({"email": "not-an-email", "password": "short"}).encode("utf-8"),
        )

        self.assertEqual(status_code, 422)
        self.assertEqual(payload["error"], "invalid_params")

    def test_register_rejects_invalid_json(self) -> None:
        status_code, payload = build_response("POST", "/register", b"{invalid")

        self.assertEqual(status_code, 400)
        self.assertEqual(payload["error"], "invalid_json")

    def test_register_rejects_duplicate_email(self) -> None:
        body = dumps({"email": "test@example.com", "password": "password123"}).encode("utf-8")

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
