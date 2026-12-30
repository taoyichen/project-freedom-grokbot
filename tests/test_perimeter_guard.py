"""Tests for the clean repository perimeter guard."""

from __future__ import annotations

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
GUARD_SCRIPT = REPO_ROOT / "guards" / "verify_clean_repository_perimeter.py"


class TestPerimeterGuard(unittest.TestCase):
    def test_guard_passes_on_repository_root(self) -> None:
        result = subprocess.run(
            [sys.executable, str(GUARD_SCRIPT), str(REPO_ROOT)],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("OPEN_RESEARCH_GIT_PERIMETER_CLEAN", result.stdout)

    def test_guard_blocks_disqualified_dependency_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            target = Path(tmp_dir)
            (target / "pyproject.toml").write_text(
                'dependencies = ["anthropic>=0.1"]\n',
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(GUARD_SCRIPT), str(target)],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Disqualified dependency token", result.stderr)


if __name__ == "__main__":
    unittest.main()
