import base64
import json
import unittest

from security import create_token, hash_password


def _decode_segment(segment: str) -> dict[str, str]:
    padding = "=" * (-len(segment) % 4)
    encoded = f"{segment}{padding}".encode("ascii")
    return json.loads(base64.urlsafe_b64decode(encoded).decode("utf-8"))


class SecurityTests(unittest.TestCase):
    def test_hash_password_uses_a_non_plaintext_representation(self) -> None:
        password_hash = hash_password("s3cret-password")

        self.assertTrue(password_hash.startswith("pbkdf2_sha256$"))
        self.assertNotEqual(password_hash, "s3cret-password")

    def test_create_token_is_stable_and_uses_email_as_subject(self) -> None:
        token = create_token("test@example.com")

        self.assertEqual(token, create_token("test@example.com"))
        header_segment, payload_segment, signature_segment = token.split(".")
        self.assertEqual(_decode_segment(header_segment), {"alg": "HS256", "typ": "JWT"})
        self.assertEqual(_decode_segment(payload_segment), {"sub": "test@example.com"})
        self.assertTrue(signature_segment)


if __name__ == "__main__":
    unittest.main()
