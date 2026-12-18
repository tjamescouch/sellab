"""The gallery of defaults is a measurement, so it is pinned: CI
replays the quick rows against a sel checkout and holds each row's
status, chosen target and picture kind to examples/manifest.json. A
drift here means the defaults changed what they draw -- which may be
an improvement, but never a silent one."""
import os
import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SEL = os.environ.get("SEL_REPO")

pytestmark = pytest.mark.skipif(
    not SEL, reason="SEL_REPO not set (point it at a sel checkout)")

QUICK = "hello,pendulum,color,tunneling"


def test_the_quick_rows_match_the_manifest():
    r = subprocess.run(
        [sys.executable, str(ROOT / "examples" / "make_gallery.py"),
         "--check", QUICK],
        capture_output=True, text=True, timeout=900, cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr
    lines = [l for l in r.stdout.splitlines() if l.startswith("ok ")]
    assert len(lines) == len(QUICK.split(","))
