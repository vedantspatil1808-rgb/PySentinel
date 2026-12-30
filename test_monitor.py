"""Tests for monitor.py. Run with: python -m unittest -v"""

import os
import tempfile
import unittest

import monitor


class MonitorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = self.temp.name
        os.mkdir(os.path.join(self.folder, "sub"))
        for name, size in (("a.txt", 10), ("b.JPG", 300), (os.path.join("sub", "c.jpg"), 200)):
            with open(os.path.join(self.folder, name), "wb") as handle:
                handle.write(b"x" * size)

    def tearDown(self):
        self.temp.cleanup()

    def test_human_size(self):
        self.assertEqual(monitor.human_size(5242880), "5.0 MB")
        self.assertEqual(monitor.human_size(512), "0.5 KB")
        self.assertEqual(monitor.human_size(1048575), "1.0 MB")

    def test_folder_size_includes_subfolders(self):
        self.assertEqual(monitor.folder_size(self.folder), 510)

    def test_largest_files_are_sorted(self):
        sizes = [size for size, _ in monitor.largest_files(self.folder, 2)]
        self.assertEqual(sizes, [300, 200])

    def test_extensions_ignore_case(self):
        self.assertEqual(monitor.count_extensions(self.folder)[".jpg"], 2)

    def test_log_appends_one_line_per_run(self):
        log = os.path.join(self.folder, "log.txt")
        for _ in range(2):
            monitor.append_log(log, "2026-01-01 10:00:00", 50.0, 510, self.folder)
        with open(log, encoding="utf-8") as handle:
            self.assertEqual(len(handle.readlines()), 2)


if __name__ == "__main__":
    unittest.main()
