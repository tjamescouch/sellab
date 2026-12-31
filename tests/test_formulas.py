"""The formula above each example's sel in the browser page. It is made from
the program by tools/make_formulas.py and must say what the program says."""
import importlib.util
import json
import os
import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
VIEWER = ROOT / "examples" / "viewer"
EXAMPLES = json.loads((VIEWER / "examples.json").read_text())

spec = importlib.util.spec_from_file_location("make_formulas", ROOT / "tools" / "make_formulas.py")
make = importlib.util.module_from_spec(spec)
spec.loader.exec_module(make)


def stored(name):
    return json.loads((VIEWER / "formulas" / f"{name}.json").read_text())


def test_every_example_has_one_and_the_page_shows_it():
    assert {p.stem for p in (VIEWER / "formulas").glob("*.json")} == {e["name"] for e in EXAMPLES}
    page = (VIEWER / "repl.mjs").read_text()
    assert "showFormula(formula)" in page and 'from "./formulas.mjs"' in page


@pytest.mark.parametrize("name", [e["name"] for e in EXAMPLES])
def test_nothing_in_the_program_is_missing_from_its_formula(name):
    """Not by way of the printer: every name and number of the program, and
    every constraint, looked for in the TeX."""
    f = stored(name)
    tex = " ".join(f["tex"])
    assert all(m.startswith("<math") for m in f["math"] if m)
    kept, skipping = [], False
    for line in f["program"].split("\n"):
        line = re.sub(r"--.*", "", line)
        if line[:1].strip():
            skipping = bool(re.match(r"\w+\s+via\b|picture", line)) and "@" not in line
        if not skipping:
            kept.append(line)
    sel = "\n".join(kept)
    flat = re.sub(r"\\(mathrm|operatorname\*?|text)\{([^}]*)\}", r" \2 ", tex).replace("\\_", "_")
    flat_words = set(re.findall(r"[A-Za-z_][\w]*", flat)) | set(re.findall(r"\\([A-Za-z]+)", tex))
    joined = re.sub(r"[^A-Za-z0-9.]", "", flat)
    spelled = {"lam": "lambda", "eps": "varepsilon", "epsilon": "varepsilon", "exp": "exp", "int": "int"}
    syntax = {"where", "st", "R", "Z", "B", "int", "exp", "abs", "sqrt", "floor", "select", "dx", "dy", "lap", "div",
              "KL", "E", "N", "inf"}
    for word in set(re.findall(r"(?<![\w.])[A-Za-z_]\w*", re.sub(r'"[^"]*"', "", sel))) - syntax:
        stem = re.match(r"([A-Za-z]+?)(?:_(\w+)|_?(\d+))?$", word)
        ok = word in flat_words or spelled.get(word) in flat_words or re.sub(r"[^A-Za-z0-9]", "", word) in joined
        if not ok and stem:
            ok = spelled.get(stem[1], stem[1]) in flat_words and (stem[2] or stem[3] or "") in flat
        assert ok, f"{word} is in the program and not in its formula"
    # a product with 1.0 is left out, and 0 - x is -x; every other number is there
    tex_numbers = {float(n) for n in re.findall(r"\d+\.?\d*", tex)}
    for n in set(re.findall(r"(?<![\w.])(\d+\.\d+|\d+(?=\.\.)|\d+)(?![\w.])", sel)):
        assert float(n) in tex_numbers | {0.0, 1.0}, f"{n} is in the program and not in its formula"
    if not re.search(r"\bst\b", sel):
        assert "s.t." not in tex


@pytest.mark.skipif(not os.environ.get("SEL_REPO"), reason="needs a sel checkout (set SEL_REPO)")
@pytest.mark.parametrize("example", EXAMPLES, ids=lambda e: e["name"])
def test_it_is_what_sels_own_parser_reads(example):
    from sel import nodes, parser
    f = stored(example["name"])
    assert make.formulas(f["program"], nodes, parser, make.loaded(example)) == f["tex"], \
        "run python tools/make_formulas.py path/to/sel"
    tree = parser.parse(f["program"])
    wanted = sum(len(x.constraints or ()) for x in make.walk(tuple(tree)) if isinstance(x, nodes.Binder))
    shown = sum(len(re.findall(r"s\.t\.", row)) for row in " ".join(f["tex"]).split(r" \\ "))
    assert shown == wanted


@pytest.mark.parametrize("source,tex", [
    ("z[i] = W[i, j] v[j] + b[i]", r"\left(\sum_{j} W_{i,j}\, v_{j}\right) + b_{i}"),
    ("A : [n, n]\nB : [n, n]\nC = A * B", r"A \odot B"),
    ("A : [n, n]\nB : [n, n]\nC = A B", r"A\, B"),
    ("f(x) = x\ng(x) = x\nh = f >> g", r"g \circ f"),
    ("y = (a - b)^2 / (2 c)", r"\frac{(a - b)^{2}}{2\, c}"),
    ("y = -(a + b) - (c - d)", r"-(a + b) - (c - d)"),
    ("w = @[x: [n]] x . x st x[i] >= 1", r"x_{i} \ge 1\ \ \forall i"),
])
def test_the_rules_tex_has_to_spell_out(source, tex):
    sel = pytest.importorskip("sel")
    from sel import nodes, parser
    assert tex in " ".join(make.formulas(source, nodes, parser)), sel
