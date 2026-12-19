"""The dark gallery is the REPL's own work: each recipe prints what the
README and examples/dark.py say it prints, and leaves a dark figure."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
spec = importlib.util.spec_from_file_location("dark", ROOT / "examples" / "dark.py")
dark = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dark)


@pytest.mark.parametrize("name", dark.SESSIONS)
def test_recipe(name, tmp_path):
    from PIL import Image

    said, want = dark.play(dark.SESSIONS[name], tmp_path / "f.png")
    assert said == want
    assert Image.open(tmp_path / "f.png").convert("L").getpixel((2, 2)) < 40
    assert f"docs/dark/{name}.png" in (ROOT / "README.md").read_text()
