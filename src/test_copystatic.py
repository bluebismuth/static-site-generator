import os
import tempfile
import unittest

from copystatic import copy_directory


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as file:
        file.write(text)


class TestCopyDirectory(unittest.TestCase):
    def test_copies_nested_files(self):
        with tempfile.TemporaryDirectory() as root:
            write(f"{root}/static/a.css", "body{}")
            write(f"{root}/static/images/b/c.png", "png")
            copy_directory(f"{root}/static", f"{root}/public")
            with open(f"{root}/public/a.css") as file:
                self.assertEqual(file.read(), "body{}")
            with open(f"{root}/public/images/b/c.png") as file:
                self.assertEqual(file.read(), "png")

    def test_removes_old_destination_contents(self):
        with tempfile.TemporaryDirectory() as root:
            write(f"{root}/static/new.txt", "new")
            write(f"{root}/public/stale/old.txt", "old")
            copy_directory(f"{root}/static", f"{root}/public")
            self.assertTrue(os.path.exists(f"{root}/public/new.txt"))
            self.assertFalse(os.path.exists(f"{root}/public/stale"))

    def test_creates_missing_destination(self):
        with tempfile.TemporaryDirectory() as root:
            write(f"{root}/static/x.txt", "x")
            copy_directory(f"{root}/static", f"{root}/public")
            self.assertTrue(os.path.isfile(f"{root}/public/x.txt"))

    def test_source_is_left_intact(self):
        with tempfile.TemporaryDirectory() as root:
            write(f"{root}/static/x.txt", "x")
            copy_directory(f"{root}/static", f"{root}/public")
            self.assertTrue(os.path.isfile(f"{root}/static/x.txt"))


if __name__ == "__main__":
    unittest.main()
