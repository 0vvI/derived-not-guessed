import filecmp
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDY = os.path.join(ROOT, "study")


def copy_study(tmp_path):
    dst = tmp_path / "study"
    shutil.copytree(STUDY, dst, ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
    return dst


def test_tables_and_per_test_regenerate_byte_identical(tmp_path):
    dst = copy_study(tmp_path)
    for script in ("tables.py", "per_test.py"):
        r = subprocess.run([sys.executable, script], cwd=dst, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[-2000:]
    assert filecmp.cmp(os.path.join(STUDY, "results", "tables.md"), dst / "results" / "tables.md", shallow=False)
    assert filecmp.cmp(os.path.join(STUDY, "results", "per_test.md"), dst / "results" / "per_test.md", shallow=False)
