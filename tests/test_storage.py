import unittest

from storage import add_user, clear_users, get_user, list_users


class StorageTests(unittest.TestCase):
    def setUp(self) -> None:
        clear_users()

    def test_add_user_stores_and_returns_a_record(self) -> None:
        record = add_user("test@example.com", "hash-value")

        self.assertEqual(record.email, "test@example.com")
        self.assertEqual(record.password_hash, "hash-value")
        self.assertEqual(get_user("test@example.com"), record)
        self.assertEqual(list_users(), [record])

    def test_add_user_rejects_duplicates(self) -> None:
        add_user("test@example.com", "hash-value")

        with self.assertRaisesRegex(ValueError, "user already exists"):
            add_user("test@example.com", "other-hash")


if __name__ == "__main__":
    unittest.main()
