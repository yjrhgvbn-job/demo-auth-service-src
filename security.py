import base64
import hashlib
import hmac
import json
import os


_PASSWORD_SALT = os.environ.get(
    "DEMO_AUTH_PASSWORD_SALT",
    "demo-auth-service-password-salt",
).encode("utf-8")
_TOKEN_SECRET = os.environ.get(
    "DEMO_AUTH_TOKEN_SECRET",
    "demo-auth-service-token-secret",
).encode("utf-8")
_TOKEN_HEADER = {"alg": "HS256", "typ": "JWT"}


def _encode_segment(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def hash_password(password: str) -> str:
    if not password:
        raise ValueError("password must not be empty")

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        _PASSWORD_SALT,
        100_000,
    )
    return f"pbkdf2_sha256${_encode_segment(digest)}"


def create_token(email: str) -> str:
    if not email:
        raise ValueError("email must not be empty")

    header = _encode_segment(
        json.dumps(_TOKEN_HEADER, separators=(",", ":"), sort_keys=True).encode("utf-8")
    )
    payload = _encode_segment(
        json.dumps({"sub": email}, separators=(",", ":"), sort_keys=True).encode("utf-8")
    )
    signing_input = f"{header}.{payload}".encode("ascii")
    signature = _encode_segment(
        hmac.new(_TOKEN_SECRET, signing_input, hashlib.sha256).digest()
    )
    return f"{header}.{payload}.{signature}"
