import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any

from security import create_token, hash_password
from storage import add_user, get_user
from validation import is_valid_email, normalize_email


def _register_user(body: bytes) -> tuple[int, dict[str, Any]]:
    try:
        payload = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return HTTPStatus.BAD_REQUEST, {
            "error": "invalid_request",
            "message": "request body must be valid JSON",
        }

    if not isinstance(payload, dict):
        return HTTPStatus.BAD_REQUEST, {
            "error": "invalid_request",
            "message": "request body must be a JSON object",
        }

    email = payload.get("email")
    password = payload.get("password")

    if not isinstance(email, str) or not isinstance(password, str):
        return HTTPStatus.BAD_REQUEST, {
            "error": "invalid_request",
            "message": "email and password are required",
        }

    normalized_email = normalize_email(email)
    if not is_valid_email(normalized_email):
        return HTTPStatus.BAD_REQUEST, {
            "error": "invalid_request",
            "message": "email must be a valid email address",
        }

    if not password:
        return HTTPStatus.BAD_REQUEST, {
            "error": "invalid_request",
            "message": "password must not be empty",
        }

    if get_user(normalized_email) is not None:
        return HTTPStatus.CONFLICT, {
            "error": "user_exists",
            "message": "a user with that email already exists",
        }

    user = add_user(normalized_email, hash_password(password))
    return HTTPStatus.CREATED, {
        "email": user.email,
        "token": create_token(user.email),
    }


def build_response(method: str, path: str, body: bytes) -> tuple[int, dict[str, Any]]:
    if method == "GET" and path == "/health":
        return HTTPStatus.OK, {"status": "ok", "service": "demo-auth-service"}

    if method == "POST" and path == "/register":
        return _register_user(body)

    return HTTPStatus.NOT_FOUND, {
        "error": "not_found",
        "message": f"{method} {path} is not implemented",
    }


class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        self._handle()

    def do_POST(self) -> None:
        self._handle()

    def _handle(self) -> None:
        content_length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(content_length) if content_length else b""
        status_code, payload = build_response(self.command, self.path, body)

        encoded = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format: str, *args: object) -> None:
        return


def run(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = HTTPServer((host, port), RequestHandler)
    print(f"demo-auth-service listening on http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run()
