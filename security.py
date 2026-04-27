import base64
import hashlib
import hmac


_TOKEN_SECRET = b"demo-auth-service"


def hash_password(password: str) -> str:
    digest = hashlib.sha256(password.encode("utf-8")).hexdigest()
    return f"sha256${digest}"


def create_token(email: str) -> str:
    payload = base64.urlsafe_b64encode(email.encode("utf-8")).decode("ascii").rstrip("=")
    signature = hmac.new(_TOKEN_SECRET, email.encode("utf-8"), hashlib.sha256).digest()
    encoded_signature = base64.urlsafe_b64encode(signature).decode("ascii").rstrip("=")
    return f"demo.{payload}.{encoded_signature}"
