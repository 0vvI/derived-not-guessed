import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_check_hashes_exits_zero():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "check_hashes.py")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
