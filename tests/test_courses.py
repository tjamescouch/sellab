"""Replay every lab's figures.txt in CI and verify its handouts exist."""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_course_lab_figures_replay_cleanly():
    r = subprocess.run(
        [sys.executable, str(ROOT / "courses" / "replay.py"), "--check"],
        capture_output=True, text=True, timeout=300, cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith("ok ")]
    assert len(lines) >= 3
