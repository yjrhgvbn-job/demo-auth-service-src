import json
import re
from dataclasses import asdict, dataclass
from http import HTTPStatus
from typing import Any, Optional


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MIN_PASSWORD_LENGTH = 8


@dataclass(frozen=True)
class ValidationIssue:
    field: str
    code: str
    message: str


@dataclass(frozen=True)
class RequestValidationError:
    error: str
    message: str
    status_code: int
    details: tuple[ValidationIssue, ...]

    def to_response(self) -> dict[str, Any]:
        return {
            "error": self.error,
            "message": self.message,
            "details": [asdict(detail) for detail in self.details],
        }


@dataclass(frozen=True)
class RegistrationRequest:
    email: str
    password: str


def normalize_email(email: str) -> str:
    return email.strip().lower()


def parse_registration_request(
    body: bytes,
) -> tuple[Optional[RegistrationRequest], Optional[RequestValidationError]]:
    payload, parse_error = parse_json_object(body)
    if parse_error is not None:
        return None, parse_error

    email, email_issues = validate_email(payload.get("email"))
    password, password_issues = validate_password(payload.get("password"))
    issues = [*email_issues, *password_issues]

    if issues:
        return None, RequestValidationError(
            error="invalid_params",
            message="Request body validation failed",
            status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
            details=tuple(issues),
        )

    return RegistrationRequest(email=email, password=password), None


def parse_json_object(
    body: bytes,
) -> tuple[Optional[dict[str, Any]], Optional[RequestValidationError]]:
    try:
        payload = json.loads(body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None, RequestValidationError(
            error="invalid_json",
            message="Request body must be valid JSON",
            status_code=HTTPStatus.BAD_REQUEST,
            details=(
                ValidationIssue(
                    field="body",
                    code="invalid_json",
                    message="Request body must be valid JSON",
                ),
            ),
        )

    if not isinstance(payload, dict):
        return None, RequestValidationError(
            error="invalid_params",
            message="Request body must be a JSON object",
            status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
            details=(
                ValidationIssue(
                    field="body",
                    code="invalid_type",
                    message="Request body must be a JSON object",
                ),
            ),
        )

    return payload, None


def validate_email(value: Any) -> tuple[Optional[str], list[ValidationIssue]]:
    if value is None:
        return None, [_required_issue("email")]

    if not isinstance(value, str):
        return None, [_invalid_type_issue("email", "string")]

    normalized = normalize_email(value)
    if not normalized:
        return None, [_required_issue("email")]

    if EMAIL_PATTERN.fullmatch(normalized) is None:
        return None, [
            ValidationIssue(
                field="email",
                code="invalid_format",
                message="email must be a valid email address",
            )
        ]

    return normalized, []


def validate_password(value: Any) -> tuple[Optional[str], list[ValidationIssue]]:
    if value is None:
        return None, [_required_issue("password")]

    if not isinstance(value, str):
        return None, [_invalid_type_issue("password", "string")]

    if not value.strip():
        return None, [
            ValidationIssue(
                field="password",
                code="blank",
                message="password must not be blank",
            )
        ]

    if len(value) < MIN_PASSWORD_LENGTH:
        return None, [
            ValidationIssue(
                field="password",
                code="too_short",
                message=f"password must be at least {MIN_PASSWORD_LENGTH} characters long",
            )
        ]

    return value, []


def _required_issue(field: str) -> ValidationIssue:
    return ValidationIssue(
        field=field,
        code="required",
        message=f"{field} is required",
    )


def _invalid_type_issue(field: str, expected_type: str) -> ValidationIssue:
    return ValidationIssue(
        field=field,
        code="invalid_type",
        message=f"{field} must be a {expected_type}",
    )
