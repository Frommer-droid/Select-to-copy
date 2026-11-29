from __future__ import annotations

import unittest
from pathlib import Path
from unittest.mock import patch

from app.config import app_config


class AppConfigPathTests(unittest.TestCase):
    def test_project_root_dev_mode_is_project_root(self) -> None:
        expected = Path(__file__).resolve().parent.parent
        self.assertEqual(expected, app_config.project_root())

    def test_project_root_frozen_mode_uses_exe_dir(self) -> None:
        with (
            patch.object(app_config.sys, "frozen", True, create=True),
            patch.object(
                app_config.sys,
                "executable",
                r"C:\apps\Select-to-Copy\Select-to-Copy.exe",
            ),
        ):
            self.assertEqual(Path(r"C:\apps\Select-to-Copy"), app_config.project_root())

    def test_bundled_path_frozen_mode_uses_meipass(self) -> None:
        with (
            patch.object(app_config.sys, "frozen", True, create=True),
            patch.object(
                app_config.sys,
                "_MEIPASS",
                r"C:\apps\Select-to-Copy\_internal",
                create=True,
            ),
        ):
            self.assertEqual(
                Path(r"C:\apps\Select-to-Copy\_internal\logo.ico"),
                app_config.bundled_path("logo.ico"),
            )

    def test_bundled_path_dev_mode_uses_project_root(self) -> None:
        expected = app_config.project_root() / "logo.ico"
        self.assertEqual(expected, app_config.bundled_path("logo.ico"))


if __name__ == "__main__":
    unittest.main()