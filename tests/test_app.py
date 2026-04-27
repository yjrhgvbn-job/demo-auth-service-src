import unittest

from app import build_response


class BuildResponseTests(unittest.TestCase):
    def test_health_endpoint(self) -> None:
        status_code, payload = build_response("GET", "/health", b"")

        self.assertEqual(status_code, 200)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["service"], "demo-auth-service")

    def test_unknown_route(self) -> None:
        status_code, payload = build_response("POST", "/register", b"{}")

        self.assertEqual(status_code, 404)
        self.assertEqual(payload["error"], "not_found")


if __name__ == "__main__":
    unittest.main()
