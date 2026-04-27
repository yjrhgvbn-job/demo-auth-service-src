import re
from http import HTTPStatus
from typing import Any


_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ValidationError(Exception):
    def __init__(self, status_code: int, message: str, error: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.message = message
        self.error = error


def normalize_email(email: str) -> str:
    return email.strip().lower()


def validate_registration_payload(payload: Any) -> tuple[str, str]:
    if not isinstance(payload, dict):
        raise ValidationError(
            HTTPStatus.BAD_REQUEST,
            "Request body must be a JSON object",
            "invalid_body",
        )

    email = payload.get("email")
    password = payload.get("password")

    if not isinstance(email, str) or not isinstance(password, str):
        raise ValidationError(
            HTTPStatus.UNPROCESSABLE_ENTITY,
            "email and password must both be strings",
            "invalid_params",
        )

    normalized_email = normalize_email(email)
    if not normalized_email or _EMAIL_PATTERN.fullmatch(normalized_email) is None:
        raise ValidationError(
            HTTPStatus.UNPROCESSABLE_ENTITY,
            "email must be a valid email address",
            "invalid_params",
        )

    if len(password) < 8:
        raise ValidationError(
            HTTPStatus.UNPROCESSABLE_ENTITY,
            "password must be at least 8 characters long",
            "invalid_params",
        )

    return normalized_email, password
