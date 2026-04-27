import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any

from security import create_token, hash_password
from storage import add_user
from validation import parse_registration_request


def _build_register_response(body: bytes) -> tuple[int, dict[str, Any]]:
    request, validation_error = parse_registration_request(body)
    if validation_error is not None:
        return validation_error.status_code, validation_error.to_response()

    try:
        user = add_user(request.email, hash_password(request.password))
    except ValueError:
        return HTTPStatus.CONFLICT, {
            "error": "user_exists",
            "message": "A user with this email already exists",
        }

    return HTTPStatus.CREATED, {
        "email": user.email,
        "token": create_token(user.email),
    }


def build_response(method: str, path: str, body: bytes) -> tuple[int, dict[str, Any]]:
    if method == "GET" and path == "/health":
        return HTTPStatus.OK, {"status": "ok", "service": "demo-auth-service"}

    if method == "POST" and path == "/register":
        return _build_register_response(body)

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
