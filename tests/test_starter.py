"""What the browser page opens on: a regression, with its formula in TeX above
the sel. The formula must never say something the sel below it does not."""
import json
import pathlib
import shutil
import subprocess

import pytest

VIEWER = pathlib.Path(__file__).resolve().parent.parent / "examples" / "viewer"


def _node(body):
    if not shutil.which("node"):
        pytest.skip("node is not installed")
    head = f'import * as S from "{(VIEWER / "starter.mjs").as_uri()}";\n'
    out = subprocess.run(["node", "--input-type=module", "-e", head + body], capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def test_the_page_opens_on_it():
    assert "./starter.mjs" in (VIEWER / "repl.mjs").read_text()
    assert "if (!asked) openStarter();" in (VIEWER / "repl.mjs").read_text()


def test_the_formula_follows_the_model_and_not_the_numbers():
    got = _node("""
      const [line] = S.VARIANTS, p = S.program(line);
      console.log(JSON.stringify({
        own: S.VARIANTS.map((v) => S.variantOf(S.program(v)) === v),
        numbers: S.variantOf(p.replace("35]", "85]")) === line,
        model: S.variantOf(p.replace("+ b", "- b")),
        swap: S.VARIANTS.map((v) => S.variantOf(S.withVariant(p.replace("35]", "85]"), v)) === v),
        kept: S.withVariant(p.replace("35]", "85]"), S.VARIANTS[1]).includes("85]"),
        tex: S.VARIANTS.every((v) => S.mathml(v).includes(v.tex) && v.tex.includes("arg")),
      }))""")
    assert got == {"own": [True] * 3, "numbers": True, "model": None, "swap": [True] * 3, "kept": True, "tex": True}


def test_slips_are_named_and_the_curve_is_the_models():
    got = _node("""
      const p = S.program(S.VARIANTS[0]);
      console.log(JSON.stringify({
        fine: S.slip(p), short: S.slip(p.replace(", 35]", "]")), open: S.slip(p.replace("35]", "35")),
        bend: S.curveLines(S.program(S.VARIANTS[2])).split("\\n")[1],
        none: S.curveLines("fit = @[w: R] w^2"),
      }))""")
    assert got["fine"] == ""
    assert "hours has 8 numbers and score has 7" in got["short"]
    assert "between [ and ]" in got["open"]
    assert got["bend"] == "fig0_y[k_: 0..100] = (a fig0_x[k_]^2 + w fig0_x[k_] + b)"
    assert got["none"] is None


@pytest.mark.parametrize("which,w,b", [(0, 1.642857, 51.607143), (1, 5.579224, 39.577286)])
def test_the_answers_shown_are_sels_own(which, w, b):
    """The same program through sel itself, not the browser's solver."""
    import sel
    text = _node(f"console.log(JSON.stringify(S.program(S.VARIANTS[{which}])))")
    p = sel.Program(text + "\n")
    p.run("fit")
    assert float(p.eval("w")) == pytest.approx(w, abs=1e-4)
    assert float(p.eval("b")) == pytest.approx(b, abs=1e-4)
