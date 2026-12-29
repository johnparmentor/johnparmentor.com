"""Exercise release gates without deployment credentials or network calls."""
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, call, patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish as pages


class Release(unittest.TestCase):
    def setUp(self):
        self.rev = "a" * 40
        self.previous = pages.BASELINE
        self.current = (self.rev, "receipt")
        self.directory = Path("temp")
        self.mocks = {}
        for name in ("run", "github", "check_main", "cloud", "stage", "upload", "verify"):
            self.mocks[name] = Mock()
        patcher = patch.multiple(pages, **self.mocks)
        patcher.start()
        self.addCleanup(patcher.stop)
        pages.cloud.side_effect = [self.previous, self.previous, self.current, self.current]
        pages.upload.return_value = "preview"

    def execute(self, restore=""):
        pages.publish(self.rev, 123, restore, self.directory)

    def test_bad_ci(self):
        pages.check_main.side_effect = ValueError("checks failed")
        self.assertRaises(ValueError, self.execute)
        pages.cloud.assert_not_called()
        pages.upload.assert_not_called()

    def test_unverified_deployment(self):
        pages.cloud.side_effect = [("b" * 40, "unknown")]
        pages.github.return_value = []
        self.assertRaises(ValueError, self.execute)
        pages.upload.assert_not_called()

    def test_preview_failure(self):
        pages.verify.side_effect = ValueError("preview mismatch")
        self.assertRaises(ValueError, self.execute)
        pages.upload.assert_called_once_with(self.directory / "site", self.rev, "validated-preview")

    def test_production_changed(self):
        pages.cloud.side_effect = [self.previous, self.current]
        self.assertRaises(ValueError, self.execute)
        self.assertEqual(pages.upload.call_count, 1)

    def test_main_changed(self):
        pages.check_main.side_effect = [None, ValueError("advanced")]
        self.assertRaises(ValueError, self.execute)
        self.assertEqual(pages.upload.call_count, 1)

    def test_production_failure(self):
        pages.verify.side_effect = [None, ValueError("invalid response")]
        self.assertRaises(ValueError, self.execute)
        pages.github.assert_not_called()

    def test_restore(self):
        self.execute(self.previous[0])
        pages.upload.assert_called_once_with(self.directory / "site", self.previous[0], "restore-preview")
        pages.github.assert_not_called()

    def test_success(self):
        self.execute()
        self.assertEqual(pages.verify.call_args_list,
                         [call(self.directory / "site", host) for host in ("preview", pages.DOMAIN)])
        self.assertEqual(pages.github.call_args.args[1]["description"], self.current[1])


if __name__ == "__main__":
    unittest.main()
