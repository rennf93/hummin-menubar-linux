import os
import tempfile
import unittest
import uuid
from unittest import mock

from hummin_menubar import process


class LogTest(unittest.TestCase):
    def test_log_rotates_past_the_cap(self):
        with tempfile.TemporaryDirectory() as d:
            log = os.path.join(d, "x.log")
            process.append_to_log(log, "a" * (process.LOG_ROTATE_BYTES + 1))
            process.append_to_log(log, "fresh\n")
            with open(log) as f:
                self.assertEqual(f.read(), "fresh\n")
            self.assertEqual(os.path.getsize(log + ".old"), process.LOG_ROTATE_BYTES + 1)
            process.append_to_log(log, "more\n")
            with open(log) as f:
                self.assertEqual(f.read(), "fresh\nmore\n")

    def test_health_log_keeps_only_failures(self):
        marker = uuid.uuid4().hex
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(process, "logs_directory", return_value=d):
            self.assertEqual(process.run_logged(f"true ok-{marker}"), 0)
            self.assertEqual(process.run_logged(f"false bad-{marker}"), 1)
            with open(os.path.join(d, "hummin-menubar-health.log")) as f:
                text = f.read()
        self.assertNotIn(f"ok-{marker}", text)
        self.assertIn(f"bad-{marker}", text)


if __name__ == "__main__":
    unittest.main()
