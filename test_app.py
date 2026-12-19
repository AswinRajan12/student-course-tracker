import os
import tempfile
import unittest

from db import TaskDatabase


class TestTaskDatabase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.temp_file.close()
        self.db = TaskDatabase(self.temp_file.name)

    def tearDown(self) -> None:
        if os.path.exists(self.temp_file.name):
            os.remove(self.temp_file.name)

    def test_crud_flow(self) -> None:
        # Create
        created = self.db.create_task("Learn REST APIs", "Backend Basics", "2026-12-25")
        self.assertEqual(created["title"], "Learn REST APIs")
        self.assertEqual(created["status"], "Pending")

        # Read
        all_tasks = self.db.get_all_tasks()
        self.assertEqual(len(all_tasks), 1)

        # Update
        updated = self.db.update_task(created["id"], status="Completed")
        self.assertIsNotNone(updated)
        self.assertEqual(updated["status"], "Completed")

        # Filter
        completed = self.db.get_all_tasks(status_filter="Completed")
        self.assertEqual(len(completed), 1)

        # Delete
        deleted = self.db.delete_task(created["id"])
        self.assertTrue(deleted)
        self.assertEqual(len(self.db.get_all_tasks()), 0)


if __name__ == "__main__":
    unittest.main()
