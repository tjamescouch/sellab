"""The browser notebook, the volume seen from outside, and the viewer's deep
links. What has no page in it is run by Node; the pages are opened in a
headless Chrome where there is one."""
import functools
import http.server
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import threading

import numpy as np
import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
VIEWER = ROOT / "examples" / "viewer"
sys.path.insert(0, str(VIEWER))
import make_courses  # noqa: E402

node = pytest.mark.skipif(not shutil.which("node"), reason="needs node")
CHROME = next((p for p in [
    os.environ.get("CHROME_BIN"), shutil.which("google-chrome"), shutil.which("chromium"),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"] if p and os.path.exists(p)), None)


def run_node(script, *args, timeout=120):
    r = subprocess.run(["node", "--input-type=module", "-e", script, *map(str, args)],
                       capture_output=True, text=True, timeout=timeout)
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


# the solver as the page's worker runs it, with no worker
SOLVER = f"""
import fs from "node:fs";
const V = "{VIEWER.as_uri()}/";
const {{ run, values }} = await import(V + "sel2metal.mjs");
const {{ Notebook, split, parts, encode, decode }} = await import(V + "cells.mjs");
let solves = 0;
const exec = async (source, targets) => {{
  solves += 1;
  const got = new Map(), w = JSON.parse(await run(source, targets.join(", "), {{ onProgress: (p) => {{
    if (p.done) got.set(p.result.name, {{ ...p.result, data: p.value, params: (p.result.params || []).map((q, k) => ({{ ...q, data: p.params[k] }})) }});
  }} }}));
  if (!w.ok) return {{ ok: false, message: w.message }};
  for (let i = 0; i < w.results.length; i += 1) {{
    if (!got.has(w.results[i].name)) got.set(w.results[i].name, {{ ...w.results[i], data: await values(i), params: [] }});
  }}
  return {{ ok: true, get: (n) => got.get(n), all: got }};
}};
const from = (dir) => async (path) => {{
  try {{ const b = fs.readFileSync(dir + path); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); }} catch {{ return null; }}
}};
const seen = () => {{
  const s = {{ values: {{}}, notes: [], panels: 0, layers: 0, missing: [], compared: 0 }};
  s.hooks = {{ stopped: () => false, note: (t) => s.notes.push(t), compare: () => {{ s.compared += 1; }},
    values: (l) => l.forEach((v) => {{ s.values[v.name] = Array.from(v.data); }}),
    figure: (f) => {{ s.panels = f.panels.length; s.layers = f.panels.reduce((n, p) => n + p.layers.length, 0);
                      s.missing = [...f.missing, ...f.skipped]; }} }};
  return s;
}};
"""


def test_the_list_of_recipes_is_what_the_courses_hold():
    assert json.loads((VIEWER / "courses.json").read_text()) == make_courses.courses()
    listed = {lab["lab"] for lab in make_courses.courses()}
    there = {f"{p.parent.parent.name}/{p.parent.name}" for p in (ROOT / "courses").glob("*/*/figures.txt")}
    assert there - listed == make_courses.LEFT_OUT


@node
def test_npz_files_are_read_as_numpy_wrote_them(tmp_path):
    a = {
        "f8": np.random.default_rng(0).normal(size=(3, 4)), "f4": np.float32([1.5, -2.25]),
        "i8": np.arange(6).reshape(2, 3), "fortran": np.asfortranarray(np.arange(24.0).reshape(2, 3, 4)),
        "flag": np.array([True, False]), "one": np.float64(3.25), "n": np.int64(7), "big": np.array([1.0, 2.0], dtype=">f8"),
        "_meta": np.array('{"width": 24}'),
    }
    np.savez(tmp_path / "plain.npz", **a)
    np.savez_compressed(tmp_path / "packed.npz", **a)
    for name in ("plain", "packed"):
        got = run_node(f"""
          import fs from "node:fs"; import {{ read }} from "{(VIEWER / 'npz.mjs').as_uri()}";
          const b = fs.readFileSync(process.argv[1]);
          const z = await read(b.buffer.slice(b.byteOffset, b.byteOffset + b.length));
          console.log(JSON.stringify(Object.fromEntries(Object.entries(z).map(([k, v]) => [k, {{ shape: v.shape, text: v.text, data: v.data && Array.from(v.data) }}]))));
        """, tmp_path / f"{name}.npz")
        assert set(got) == set(a)
        assert json.loads(got["_meta"]["text"]) == {"width": 24}
        for k in set(a) - {"_meta"}:
            assert got[k]["shape"] == list(np.shape(a[k])), k
            assert got[k]["data"] == np.asarray(a[k], dtype=float).ravel().tolist(), k


@node
def test_numbers_keep_every_digit_on_the_way_into_sel():
    x = [0.1, 1 / 3, -2e-300, 5e-320, 1e300, float("inf"), float("nan"), 3.0]
    got = run_node(SOLVER + f"""
      const {{ literal }} = await import(V + "npz.mjs");
      const x = Float64Array.of(0.1, 1 / 3, -2e-300, 5e-320, 1e300, Infinity, NaN, 3);
      const r = await exec(`x = ${{literal({{ data: x, shape: [8] }})}}\\n`, ["x"]);
      console.log(JSON.stringify(Array.from(r.get("x").data, String)));
    """)
    np.testing.assert_array_equal(np.array([float(v.replace("Infinity", "inf")) for v in got]), x)


@node
def test_a_text_divides_into_cells():
    got = run_node(SOLVER + r"""
      const text = "-- about\nN = 3\n\nf = @[w: R]\n  (w - N)^2\nf via newton\n\nf\n:panel a ; x\n:add curve sin(x) ; x=0..1\n:panel b\n:add curve cos(x) ; x=0..1\n:figure\n:compare f ; g\n";
      console.log(JSON.stringify(split(text)));
    """)
    assert got == ["-- about\nN = 3", "f = @[w: R]\n  (w - N)^2\nf via newton", "f",
                   ":panel a ; x\n:add curve sin(x) ; x=0..1", ":panel b\n:add curve cos(x) ; x=0..1\n:figure",
                   ":compare f ; g"]


@node
def test_a_cell_sees_the_cells_above_as_they_are_written_now():
    got = run_node(SOLVER + r"""
      const nb = new Notebook(["N = 3", "f = @[w: R] (w - N)^2", "f", "y = 2 f"], { fetchFile: async () => null, exec });
      const ask = async (k) => { const s = seen(); await nb.run(k, s.hooks); return s; };
      const out = [(await ask(2)).values.f];
      nb.edit(0, "N = 5");
      out.push((await ask(2)).values.f, (await ask(0)).notes);
      // a plain program, that names nothing alone, has its values shown
      const plain = new Notebook(["a = b + 1", "b = 2"], { fetchFile: async () => null, exec });
      const s = seen(); await plain.run(0, s.hooks); out.push(s.values);
      let said = ""; const wrong = new Notebook(["c = nowhere + 1"], { fetchFile: async () => null, exec });
      try { await wrong.run(0, seen().hooks); } catch (e) { said = e.message; }
      out.push(said);
      console.log(JSON.stringify(out));
    """)
    assert len(got[0]) == 1 and got[2] == ["Defined N."]
    assert got[3] == {"a": [3]}
    assert "nowhere" in got[4]


@node
def test_a_notebook_survives_its_own_link():
    got = run_node(SOLVER + r"""
      const cells = ["x = [1.0, 2.0]  -- π ≤ 4", "", ":panel a ; x\n:add curve sin(x) ; x=0..1"];
      const packed = await encode(cells);
      let said = ""; try { await decode(packed.slice(0, 12)); } catch (e) { said = "refused"; }
      console.log(JSON.stringify([/^[\w-]+$/.test(packed), await decode(packed), said, cells]));
    """)
    assert got[0] is True and got[1] == got[3] and got[2] == "refused"


@node
def test_every_recipe_offered_draws_all_it_asks_for():
    """Each section stepped through a cell at a time, on the module the page
    loads. One cannot be: sel2metal does not take (P B) (Bt P), a column
    times a row, so the pendulum's Riccati solve is refused and the curves
    made from it are named as missing."""
    got = run_node(SOLVER + r"""
      const out = {};
      for (const L of JSON.parse(fs.readFileSync(new URL(V + "courses.json")))) {
        const dir = new URL(V + "../../courses/" + L.lab + "/").pathname;
        for (const [name, text] of Object.entries(parts(fs.readFileSync(dir + "figures.txt", "utf8")))) {
          const nb = new Notebook(split(text), { exec, traces: L.traces, fetchFile: from(dir) });
          const s = seen(), errors = [];
          for (let k = 0; k < nb.cells.length; k += 1) { try { await nb.run(k, s.hooks); } catch (e) { errors.push(String(e.message)); } }
          out[`${L.lab}#${name}`] = { text, errors, panels: s.panels, layers: s.layers, missing: s.missing, compared: s.compared,
                                      notes: s.notes.filter((n) => /not in the browser|not here|Could not|unknown/.test(n)) };
        }
      }
      console.log(JSON.stringify(out));
    """, timeout=900)
    refused = got.pop("fixed-point-hardware/lab02-pendulum#before_the_clip")
    assert any("cannot apply tensor" in e for e in refused["errors"])
    assert refused["missing"] and refused["panels"] == 2
    assert len(got) >= 80 - 1 - 10
    for name, r in got.items():
        text = r["text"]
        assert not r["errors"] and not r["missing"] and not r["notes"], (name, r)
        if ":compare" in text:
            assert r["compared"] == 1, name
        elif ":landscape" in text:
            assert (r["panels"], r["layers"]) == (1, 3), name
        else:
            assert r["panels"] == len(re.findall(r"^:panel", text, flags=re.M)), name
            assert r["layers"] >= len(re.findall(r"^:add", text, flags=re.M)), name


@node
def test_a_figure_says_when_its_solve_did_not_converge():
    got = run_node(SOLVER + r"""
      const out = [];
      for (const n of [2, 500]) {
        const nb = new Notebook([`f = @[w: R, z: R] (1 - w)^2 + 100 (z - w^2)^2\nf via lbfgs(${n}) start w: -1.2, z: 1.0`, "f",
          ":panel p\n:add curve z * x ; x=0..1", ":panel q\n:add curve w * x ; x=0..1\n:figure"], { fetchFile: async () => null, exec });
        const s = seen(); s.hooks.note = (t) => s.notes.push(t);
        for (const k of [2, 3]) { s.notes.length = 0; await nb.run(k, s.hooks); out.push([...s.notes]); }
      }
      console.log(JSON.stringify(out));
    """)
    assert any("NOT CONVERGED: f" in n for n in got[1]), got
    assert not any("NOT CONVERGED" in n for n in got[3]), got


INFEASIBLE = "f = @[w: R] w^2 st w >= 2, w <= 1"


def notes_of(cells):
    """The notes of each cell, run in order."""
    return run_node(SOLVER + r"""
      const nb = new Notebook(JSON.parse(process.argv[1]), { fetchFile: async () => null, exec }), out = [];
      for (let k = 0; k < nb.cells.length; k += 1) { const s = seen(); await nb.run(k, s.hooks); out.push(s.notes); }
      console.log(JSON.stringify(out));
    """, json.dumps(cells))


@node
def test_a_figure_from_an_infeasible_solve_says_so():
    got = notes_of([INFEASIBLE, "f", ":panel p\n:add curve w * x ; x=0..1\n:figure",
                    "g = @[z: R] (z - w)^2", ":panel q\n:add curve z * x ; x=0..1\n:figure"])
    for k in (2, 4):            # drawn from it, and from a solve that read it
        assert any("NOT CONVERGED: f (infeasible)" in n for n in got[k]), got


@node
@pytest.mark.parametrize("bad, said", [
    (INFEASIBLE, "NOT CONVERGED: f (infeasible)"),
    ("f = @[w: R] w\nf via lbfgs(2)", "NOT CONVERGED: f."),
])
def test_a_verdict_follows_what_is_read_from_the_solve(bad, said):
    good = "h = @[w: R] (w - 3)^2"
    plot = ":panel p\n:add curve {} * x ; x=0..1\n:figure"
    got = notes_of([bad, good, ":compare f.w ; h.w", ":data q = f.w\n:data r = h.w", plot.format("q"), "p = 2 q",
                    plot.format("p"), ":compare p ; r", "g = @[z: R] (z - q)^2", ":data s = g.z", plot.format("s"),
                    "y = q + 1", "y", ":landscape two ; 0..1, 0..1\ntwo = @[a: R, b: R] (a - q)^2 + b^2",
                    plot.format("r"), ":compare r ; h.w", "q = 3", plot.format("q")])
    warned = [k for k, notes in enumerate(got) if any(said in n for n in notes)]
    assert warned == [2, 3, 4, 6, 7, 9, 10, 12, 13], got
    # neither what was read from the good solve nor a name since given anew
    assert not any("NOT CONVERGED" in n for k in (14, 15, 16, 17) for n in got[k]), got


@node
def test_a_fixed_budget_is_no_verdict_in_the_notebook():
    start = "f = @[w: R] (w - 3)^4\nf via "
    plot = ":panel p\n:add curve w * x ; x=0..1\n:figure"
    for via, said in [("adam(0.001, 5)", "budget"), ("lbfgs(2) >> adam(0.001, 5)", "budget"),
                      ("sgd(0.0001, 5)", "budget"), ("adam(0.001, 5) >> lbfgs(2)", "stall")]:
        got = notes_of([start + via, plot, ":data q = f.w", ":compare q ; 2 q"])
        for k in (1, 2, 3):
            text = " ".join(got[k])
            assert ("No convergence verdict (fixed budget): f." in text) == (said == "budget"), (via, got)
            assert ("NOT CONVERGED" in text) == (said == "stall"), (via, got)


ONE = "h = @[w: R] (w - 3)^2"
TWO = "h = @[a: R, w: R] (a - 2)^2 + (w - 7)^2"
VECTOR = "h = @[w: [3]] ||w - [1.0, 2.0, 4.0]||^2"


def told(cells, probes=True):
    """What each cell shows, run in order: its numbers, notes and error. With
    `probes` off the solver gives no answer when asked what weights are read."""
    return run_node(SOLVER + r"""
      const mute = process.argv[2] === "mute", out = [];
      const ask = async (source, targets) => mute && /\bprobe\d/.test(source) ? { ok: false, message: "no answer" } : exec(source, targets);
      const nb = new Notebook(JSON.parse(process.argv[1]), { fetchFile: async () => null, exec: ask });
      for (let k = 0; k < nb.cells.length; k += 1) {
        const s = seen(), o = { sides: [], ends: [], error: "" };
        const figure = s.hooks.figure;
        s.hooks.figure = (f) => { figure(f); f.panels.forEach((p) => p.layers.forEach((l) => o.ends.push(l.y[l.y.length - 1]))); };
        s.hooks.compare = (c) => { o.sides = [Array.from(c.x), Array.from(c.y)]; };
        try { await nb.run(k, s.hooks); } catch (e) { o.error = String(e.message); }
        out.push({ ...o, values: s.values, notes: s.notes, layers: s.layers });
      }
      console.log(JSON.stringify(out));
    """, json.dumps(cells), "" if probes else "mute")


def prompt(*lines):
    """The same at sellab's own prompt."""
    from sellab._repl import Repl
    r = Repl()
    for text in lines:
        for line in text.split("\n"):
            r.feed(line)
        r.feed("")
    return r


def python(r, expr):
    return np.asarray(r.s.program.ev.value(r.s.eval(expr))).ravel()


@node
@pytest.mark.parametrize("solve", [ONE, TWO, VECTOR])
def test_an_unknown_named_with_its_selection_is_never_a_wrong_number(solve):
    size = 3 if solve is VECTOR else 1
    r = prompt(solve, "h", ":data q = h.w")
    want = np.asarray(r._matrix("h.w")).ravel()         # a whole side of :compare
    assert want.size == size
    norm = "||z - {}||^2" if size == 3 else "(z - {})^2"
    later = f"g = @[z: {'[3]' if size == 3 else 'R'}] {norm}"
    one = "{}[1]" if size == 3 else "{}"
    plot = ":panel p\n:add curve " + one + " * x ; x=0..1\n:figure"
    cells = [solve, ":compare h.w ; h.w", ":compare 2 h.w ; h.w", plot.format("h.w"), later.format("h.w"), "g",
             "y = 2 h.w", "y", "s(x) = x " + one.format("h.w"), "s2 = s(2)", "s2"]
    got = told(cells)
    np.testing.assert_allclose(got[1]["sides"], [want, want], atol=1e-6)
    for k in range(2, len(cells)):
        if k == 9:
            continue                                    # defines and reads nothing itself
        said = got[k]["error"] + " ".join(got[k]["notes"])
        assert "h.w" in said and ":data q = h.w" in said, (k, got[k])
        assert not got[k]["sides"] and not got[k]["values"] and not got[k]["layers"], (k, got[k])

    # the way it points to gives what the prompt gives
    got = told([solve, ":data q = h.w", ":compare 2 q ; h.w", plot.format("q"), later.format("q"), "g", "y = 2 q", "y"])
    assert not any(c["error"] for c in got), got
    r = prompt(solve, "h", ":data q = h.w", later.format("q"), "g", "y = 2 q")
    np.testing.assert_allclose(got[2]["sides"], [python(r, "2 q"), want], atol=1e-6)
    np.testing.assert_allclose(got[3]["ends"], python(r, one.format("q")), atol=1e-6)
    np.testing.assert_allclose(got[5]["values"]["g"], python(r, "z"), atol=1e-5)
    np.testing.assert_allclose(got[7]["values"]["y"], python(r, "y"), atol=1e-6)


@node
@pytest.mark.parametrize("program", [
    "y = h.w\n  where h = 2",                           # a local h, with the solved w
    "f(h) = h.w + 1\ny = f(2)",
    "y = +[h: 1..3] h.w",
    "y = h . w",                                        # said to be a product
    "y = h·w",
    "c = [1.0, 2.0]\nd = [3.0, 5.0]\ny = c.d",          # neither is a selection
    "c = 2\ny = c.w",
    "c = 5\ny = h.c",                                   # no unknown of h
])
def test_a_product_written_with_a_dot_stays_one(program):
    r = prompt(ONE, "h", program)
    got = told([ONE, program, "y"])
    assert not any(c["error"] for c in got), got
    np.testing.assert_allclose(got[2]["values"]["y"], python(r, "y"), atol=1e-6)


@node
def test_a_dotted_unknown_is_told_from_a_product_wherever_the_solve_is_written():
    # its head over two lines, or in a cell below; and only what is read is refused
    for solve in ("h = @[\n    w: R] (w - 3)^2", "h = @[θ: R] (θ - 3)^2"):
        name = "h.θ" if "θ" in solve else "h.w"
        asked = name.replace("θ", "theta")              # one name to sel; :data takes this one
        got = told([solve, f"y = {name}", "y", "c = 4", "c", f":compare {name} ; c"])
        assert all(f":data q = {asked}" in got[k]["error"] for k in (1, 2)), got
        assert got[4]["values"] == {"c": [4]}
        np.testing.assert_allclose(got[5]["sides"], [[3], [4]], atol=1e-6)
    # the other ways to read an expression: a sweep's plot, and a landscape
    got = told([ONE, "N = 1\nk = @[v: R] (v - N)^2", ":panel p\n:add follow k N = 1..2 (2) plot h.w\n:figure",
                "two = @[a: R, b: R] (a - h.w)^2 + b^2", ":landscape two ; 0..9, -1..1"])
    for k in (2, 4):
        assert ":data q = h.w" in got[k]["error"] + " ".join(got[k]["notes"]) and not got[k]["layers"], got[k]
    got = told(["y = h.w", ONE, "y"])
    assert all(":data q = h.w" in got[k]["error"] for k in (0, 2)), got


@node
@pytest.mark.parametrize("solve", [
    "h = @ (?w - 3)^2", "h = argmin (?w - 3)^2", "h = @[w] (w - 3)^2", "h = (@[w: R] (w - 3)^2)",
    "h = min[w: R] (w - 3)^2"])
def test_a_dotted_unknown_is_known_however_the_solve_is_written(solve):
    r = prompt(solve, "h", ":data q = h.w")
    want = float(np.asarray(r.s.data["q"]))
    got = told([solve, ":compare h.w ; 3", "y = h.w", "y", ":data q = h.w", "q",
                ":panel p\n:add curve h.w x ; x=0..1\n:figure"])
    np.testing.assert_allclose(got[1]["sides"], [[want], [3]], atol=1e-6)
    np.testing.assert_allclose(got[5]["values"]["q"], want, atol=1e-6)
    assert not got[2]["values"] and not got[3]["values"] and not got[6]["layers"], got
    for k in (3, 6):
        assert ":data q = h.w" in got[k]["error"] + " ".join(got[k]["notes"]), got[k]


@node
def test_a_network_s_weight_is_an_unknown_by_the_solver_s_own_answer():
    net = ("lin(n, m) ? W[m, n], b[m] = \\x. W x + b\nnet = lin(1, 1)\n"
           "fit = @ sum((net([1.0]) - [2.0])^2) + sum((net([2.0]) - [3.0])^2)")
    got = told([net, ":compare fit.lin0.b ; [1.0]", "y = fit.lin0.b", "y"])
    np.testing.assert_allclose(got[1]["sides"], [[1], [1]], atol=1e-4)
    assert ":data q = fit.lin0.b" in got[3]["error"] and not got[3]["values"], got


NET = ("xs[r: 0..31] = r / 16 - 1\nys[r: 0..31] = xs[r]^2\nlin(n, m) ? W[m, n], b[m] = \\x. W x + b\n"
       "act(d) ? U[d, d] = \\x. tanh(U x)\nnet = lin(1, 4) >> act(4) >> lin(4, 1)")
FIT = "fit = @ +[r: 0..31] sum((net([xs[r]]) - ys[r])^2)\nfit via lbfgs(5)"
LINE = "lin(n, m) ? W[m, n], b[m] = \\x. W x + b\nnet = lin(1, 1)"
EASY = "easy = @ sum((net([1.0]) - [2.0])^2) + sum((net([2.0]) - [3.0])^2)\neasy via lbfgs(200)"
HARD = "hard = @ sum((net([1.0]) - [5.0])^4) + sum((net([2.0]) - [9.0])^4)\nhard via lbfgs(1)"


def says(cell, name):
    return f"NOT CONVERGED: {name}" in cell["error"] + " ".join(cell["notes"])


@node
@pytest.mark.parametrize("fit", [
    FIT, FIT.replace("@ +", "@[net] +"),
    # it names the network through a definition: solved again with what reads it
    "loss = +[r: 0..31] sum((net([xs[r]]) - ys[r])^2)\nfit = @ loss\nfit via lbfgs(5)"])
def test_a_network_reads_as_the_fit_that_trained_it(fit):
    curve = ":panel p\n:add curve net([x])[0] ; x=-1..1\n:figure"
    cells = [NET, fit, "fit", "n0 = net([1.0])[0]", "n0", curve, ":compare [net([1.0])[0], net([0.5])[0]] ; [ys[31], ys[24]]",
             "h(x) = net([x])[0]\nn1 = 2 h(1)", "n1", "far = @[z: R] (z - h(1))^2", "far", ":data W = fit.lin0.W", "xs0 = xs[0]", "xs0"]
    got = told(cells)
    assert not any(c["error"] for c in got), got
    for k in (4, 5, 6, 8, 10, 11):
        assert says(got[k], "fit"), (cells[k], got[k])
    assert not says(got[13], "fit")                     # the data it was fitted to
    r = prompt(NET, fit, "fit")
    assert r.last_witness.converged is False
    # the same start is not shared with Python, but both are the fitted net's
    assert got[4]["values"]["n0"][0] == pytest.approx(got[5]["ends"][0]) and got[4]["values"]["n0"][0] > 0


@node
def test_a_network_that_is_untrained_or_well_trained_is_not_blamed():
    got = told([LINE, EASY, "easy", "y = net([3.0])[0]", "y"])
    np.testing.assert_allclose(got[4]["values"]["y"], 4, atol=1e-4)
    assert not got[4]["notes"], got
    # another network of the same layers, beside one whose fit stalled
    got = told([NET, "other = lin(1, 4) >> act(4) >> lin(4, 1)", FIT, "fit", "y = other([1.0])[0]", "y", "z = net([1.0])[0]", "z"])
    assert not got[5]["notes"] and says(got[7], "fit"), got


@node
@pytest.mark.parametrize("first, last, stalled", [(EASY, HARD, True), (HARD, EASY, False)])
def test_with_two_fits_the_verdict_is_that_of_the_one_whose_weights_are_used(first, last, stalled):
    names = [t.split(" ")[0] for t in (first, last)]
    got = told([LINE, first, last, *names, "y = net([3.0])[0]", "y", ":compare net([3.0]) ; [4.0]"])
    for k in (6, 7):
        assert says(got[k], "hard") == stalled and not says(got[k], "easy"), got[k]
    if not stalled:
        np.testing.assert_allclose(got[6]["values"]["y"], 4, atol=1e-4)
    r = prompt(LINE, first, last, *names)
    r.feed(":plot net([x])[0] ; x=0..1")
    assert ("NOT CONVERGED" in r._evidence_for("net([3.0])")[0]) == stalled
    # neither fit read the other's weights
    assert not says(got[3], names[1]) and not says(got[4], names[0]), got


@node
def test_every_fit_left_short_is_named_when_the_solver_does_not_say_which_was_read():
    cells = [LINE, HARD, "hard", "y = net([3.0])[0]", "y"]
    asked, unasked = told(cells), told(cells, probes=False)
    assert says(asked[4], "hard") and says(unasked[4], "hard"), unasked
    assert unasked[4]["values"] == asked[4]["values"]
    # and nobody when every fit was solved
    assert silent(told([LINE, EASY, "easy", *cells[3:]], probes=False)[4])


TOP = ("top = @[net2] sum((net2(net([1.0])) - [2.0])^2) + sum((net2(net([2.0])) - [3.0])^2)\n"
       "top via lbfgs(200)")
Y, CURVE = "y = net([3.0])[0]", ":panel p\n:add curve net([x])[0] ; x=0..3\n:figure"


def silent(cell):
    return not cell["error"] and "CONVERGED" not in " ".join(cell["notes"])


@node
@pytest.mark.parametrize("first, last, stalled", [(EASY, HARD, True), (HARD, EASY, False)])
def test_what_reads_a_network_is_worked_out_anew_after_a_refit(first, last, stalled):
    a, b = (t.split(" ")[0] for t in (first, last))
    far = "far = @[z: R] (z - net([3.0])[0])^2"
    got = told([LINE, first, a, Y, "y", CURVE, far, "far", ":data q = far.z", last, b, "y", "z = y + 1", "z", CURVE, "far", "q"])
    assert not any(c["error"] for c in got), got
    for k in (4, 5, 7):                                 # above the refit: the first fit's
        assert says(got[k], "hard") != stalled and not says(got[k], "easy"), got[k]
    for k in (11, 13, 14, 15):                          # below it: the last one's
        assert says(got[k], "hard") == stalled and not says(got[k], "easy"), got[k]
    assert says(got[16], "hard") != stalled             # what :data took above stays that
    r = prompt(LINE, first, a, Y, "y", last, b)
    now = float(np.asarray(r.s.eval("y")))
    if not stalled:
        assert now == pytest.approx(4, abs=1e-4)
        np.testing.assert_allclose(got[11]["values"]["y"], 4, atol=1e-4)
        np.testing.assert_allclose(got[13]["values"]["z"], 5, atol=1e-4)
        np.testing.assert_allclose(got[15]["values"]["far"], 4, atol=1e-4)
        assert got[14]["ends"][-1] == pytest.approx(4, abs=1e-4)
    assert ("NOT CONVERGED" in r._evidence_for("y")[0]) == stalled


@node
def test_a_cell_above_a_refit_does_not_use_the_fit_below_it():
    whole = told([LINE, HARD, "hard", CURVE, Y, "y", EASY, "easy"])
    alone = told([LINE, HARD, "hard", CURVE, Y, "y"])
    assert whole[3]["ends"] == alone[3]["ends"] and whole[5]["values"] == alone[5]["values"]
    assert says(whole[3], "hard") and says(whole[5], "hard")
    # what a cell above does use may still be defined below it
    got = told(["y = a + 1", "y", "a = b\nb = 2"])
    assert got[1]["values"]["y"] == [3]


@node
def test_a_fit_writes_only_the_weights_it_solves_for():
    reads = ["net([3.0])[0]", "net2(net([3.0]))[0]"]
    ask = [t for k, e in enumerate(reads) for t in (f"r{k} = {e}", f"r{k}")]
    got = told([LINE + "\nnet2 = lin(1, 1)", HARD, TOP, "hard", "top", *ask, CURVE, ":compare net([3.0]) ; [4.0]",
                ":data W2 = top.lin1.W", "v = W2[0, 0]", "v", "n = net2([3.0])[0]", "n"])
    assert not any(c["error"] for c in got), got
    for k in (4, 6, 8, 9, 10, 11, 13, 15):
        assert says(got[k], "hard"), (k, got[k])
    r = prompt(LINE, "net2 = lin(1, 1)", HARD, TOP, "hard", "top")
    for e in reads:
        assert "NOT CONVERGED" in r._evidence_for(e)[0]
    # the same with nothing stalled below net2
    got = told([LINE + "\nnet2 = lin(1, 1)", EASY, TOP, "easy", "top", *ask])
    assert all(silent(c) for c in got), got


MUTUAL = [LINE + "\nnet2 = lin(1, 1)",
          "a1 = @[net] sum((net2(net([1.0])) - [1.0])^2) + sum((net([2.0]) - [3.0])^2)\na1 via lbfgs(300)",
          "b1 = @[net2] sum((net2(net([1.0])) - [1.0])^2) + sum((net2(net([2.0])) - [4.0])^2)\nb1 via lbfgs(300)"]


def older(cell):
    """Which solve the cell says is out of date."""
    return re.findall(r"OUT OF DATE: (\w+) was solved before (\w+)", " ".join(cell["notes"]))


@node
@pytest.mark.parametrize("probes", [True, False])
@pytest.mark.parametrize("first, last, own", [("a1", "b1", "net2"), ("b1", "a1", "net")])
def test_two_networks_fitted_on_each_other_say_which_fit_is_the_older(first, last, own, probes):
    whole, other = "net2(net([2.0]))[0]", {"net": "net2", "net2": "net"}[own]
    nets, *fits = MUTUAL
    # each reads the other's network, so both are fitted once by themselves
    nets += "".join(f"\n{n}_ = @[{n}] sum(({n}([1.0]) - [2.0])^2) + sum(({n}([2.0]) - [3.0])^2)\n{n}_ via lbfgs(200)"
                    for n in ("net", "net2"))
    fits.sort(key=lambda f: not f.startswith(first))          # they run as they are written
    got = told([nets, fits[0], first, f"p = {whole}", "p", fits[1], last, f"y = {whole}", "y",
                ":panel p\n:add curve net2(net([x]))[0] ; x=0..2\n:figure", f":compare [{whole}, 1.0] ; [4.0, 1.0]",
                "far = @[z: R] (z - y)^2", "far", f"n = {other}([2.0])[0]", "n", f"m = {own}([2.0])[0]", "m",
                "c = 3", "c"], probes)
    assert not any(c["error"] for c in got), got
    assert not older(got[4])                                  # above the second fit
    for k in (8, 9, 10, 12, 14):
        assert older(got[k]) == [(first, last)], (k, got[k])
    assert older(got[16]) == ([] if probes else [(first, last)])   # the newer fit's own network
    assert not older(got[18])


ALONE = "pre = @[net] sum((net([1.0]) - [1.0])^2) + sum((net([2.0]) - [3.0])^2)\npre via lbfgs(200)"
FAR = "far = @[z: R] (z - net([3.0])[0])^2"


@node
@pytest.mark.parametrize("solve, reads", [
    (TOP, "y = net2([2.0])[0]"), (FAR, "y = 2 far"), ("g = net([3.0])[0]\nfar = @[z: R] (z - g)^2", "y = far")])
def test_a_solve_over_a_network_that_nothing_has_trained_is_refused(solve, reads):
    nets, name = LINE + "\nnet2 = lin(1, 1)", "top" if solve is TOP else "far"
    want = f"{name} reads net, which no fit above it has trained: fit net above {name} first"
    show = [name, reads, "y", ":panel p\n:add curve y x ; x=0..1\n:figure", ":compare y ; 1"]
    got = told([nets, solve, *show])
    for k in (2, 4, 5, 6):
        assert want in got[k]["error"] + " ".join(got[k]["notes"]), (k, got[k])
        assert not got[k]["values"] and not got[k]["layers"] and not got[k]["sides"], (k, got[k])
    # what it says to do, and then the number is the prompt's
    got = told([nets, ALONE, solve, *show])
    assert not any(c["error"] for c in got), got
    r = prompt(nets, ALONE, solve, "pre", name, reads)
    np.testing.assert_allclose(got[5]["values"]["y"], python(r, "y"), atol=1e-3)
    # written below, it comes too late for a fit, and is itself sound; what
    # changes no weight is worked out anew in every cell
    got = told([nets, solve, name, ALONE, "pre", "n = net([2.0])[0]", "n", reads, "y"])
    assert want in got[2]["error"] and not got[4]["error"], got
    assert (want in got[8]["error"]) == (solve is TOP), got
    np.testing.assert_allclose(got[6]["values"]["n"], 3, atol=1e-3)


@node
def test_a_network_that_is_named_and_not_read_is_no_reason_to_refuse():
    fit = "al = @[net2] sum((net2([1.0]) - [k])^2) where k = snd((net, 2.0))\nal via lbfgs(50)"
    got = told([LINE + "\nnet2 = lin(1, 1)", fit, "al", "y = net2([1.0])[0]", "y"])
    assert not any(c["error"] for c in got), got
    np.testing.assert_allclose(got[4]["values"]["y"], 2, atol=1e-3)


@node
def test_the_first_of_two_networks_fitted_on_each_other_says_what_to_do():
    nets, a1, b1 = MUTUAL
    got = told([nets, a1, b1, "a1", "b1"])
    for k in (3, 4):
        assert "a1 reads net2, which no fit above it has trained: fit net2 above a1 first" in got[k]["error"], got
    other = ALONE.replace("pre", "pre2").replace("net", "net2")
    got = told([nets, other, a1, b1, "a1", "b1"])
    assert not any(c["error"] for c in got), got


@node
@pytest.mark.parametrize("probes", [True, False])
@pytest.mark.parametrize("fit", [
    "al = @ sum((net2(net([1.0])) - [2.0])^2)", "al = @[net, net2] sum((net2(net([1.0])) - [2.0])^2)",
    "deep = net >> net2\nal = @[deep] sum((deep([1.0]) - [2.0])^2)",
    "al = @[net] ^[net2] sum((net([1.0]) - [1.0])^2) - sum(net2(net([1.0]))^2) - sum(net2([2.0])^2)",
    "al = @[z: R] (z - 2)^2 where net = 3"])
def test_a_fit_of_every_network_it_reads_and_a_plain_read_still_work(fit, probes):
    got = told([LINE + "\nnet2 = lin(1, 1)", "y = net2(net([3.0]))[0]", "y", ":panel p\n:add curve net([x])[0] ; x=0..2\n:figure",
                fit + "\nal via adam(0.01, 3)", "al"], probes)
    assert not any(c["error"] for c in got), got
    assert got[2]["values"]["y"] and got[3]["layers"], got


@node
def test_a_refit_below_a_fit_that_read_the_network_leaves_that_one_out_of_date():
    net2 = LINE + "\nnet2 = lin(1, 1)"
    more = EASY.replace("easy", "more").replace("3.0", "7.0")
    ask = ["y = net2(net([3.0]))[0]", "y", "n = net([3.0])[0]", "n"]
    got = told([net2, EASY, TOP, "easy", "top", *ask])
    assert not any(older(c) for c in got), got                # a chain, fitted from the bottom up
    got = told([net2, EASY, TOP, more, "easy", "top", "more", *ask])
    assert older(got[8]) == [("top", "more")] and not older(got[10]), got
    # the first fit of the one network read nothing that the second changed
    got = told([net2, EASY, more, "easy", "more", ":data W = easy.lin0.W", "v = W[0, 0]", "v"])
    assert silent(got[5]) and silent(got[7]) and not older(got[5]) + older(got[7]), got


@node
def test_a_verdict_goes_to_the_network_its_fit_trained():
    # the solver numbers layers by the order it meets them, which the text decides
    stall = TOP.replace(")^2", ")^4").replace("lbfgs(200)", "lbfgs(1)")
    cells = [LINE + "\nnet2 = lin(1, 1)", EASY, stall, "easy", "top",
             "n = net([3.0])[0]", "n", "m = net2([3.0])[0]", "m", ":compare [net2([1.0])[0], net([1.0])[0]] ; [1.0, 2.0]"]
    got = told(cells)
    assert silent(got[6]) and says(got[8], "top") and says(got[9], "top"), got
    for swap in ("net = lin(1, 1)\nnet2", "net2 = lin(1, 1)\nnet"):
        got = told([LINE.replace("net = lin(1, 1)", swap + " = lin(1, 1)"), *cells[1:]])
        assert silent(got[6]) and says(got[8], "top"), got


@node
def test_a_layer_s_own_name_is_not_the_global_of_that_name():
    two = LINE + "\nnet2 = lin(1, 1)"
    cells = [two, EASY, HARD.replace("net(", "net2("), "easy", "hard", "b = net2([3.0])[0]", "b", "a = net([3.0])[0]", "a"]
    got = told(cells)
    assert says(got[6], "hard") and silent(got[8]), got
    np.testing.assert_allclose(got[8]["values"]["a"], 4, atol=1e-4)


@node
@pytest.mark.parametrize("fit, stalled", [
    (HARD, True), (EASY.replace("lbfgs(200)", "lbfgs(2000)"), False),
    # through another definition: the module does not run it by itself
    (HARD.replace("@ ", "@ loss\nloss = "), True)])
def test_a_network_made_by_a_function_keeps_its_fit_s_verdict(fit, stalled):
    made = LINE.replace("net = lin(1, 1)", "mk(d) = lin(1, d) >> lin(d, 1)\nnet = mk(2)\nspare = mk(2)")
    name = fit.split(" ")[0]
    got = told([made, fit, name, Y, "y", CURVE, "u = spare([3.0])[0]", "u"])
    assert says(got[4], name) == says(got[5], name) == stalled, got
    assert silent(got[7]), got                          # made alike, and not trained


@node
def test_fits_run_in_the_order_they_are_written():
    # named the other way round: the prompt goes by the naming, the page by the page
    got = told([LINE, HARD, EASY, "easy", "hard", Y, "y"])
    np.testing.assert_allclose(got[6]["values"]["y"], 4, atol=1e-4)
    assert silent(got[6]), got
    r = prompt(LINE, HARD, EASY, "easy", "hard")
    assert "NOT CONVERGED" in r._evidence_for("net([3.0])")[0]


@node
def test_a_path_to_an_unknown_says_so():
    r, said = prompt("h = @[w: [2]] sum((w - [3.0, 4.0])^2)", "h"), []
    r.say = lambda *a: said.append(" ".join(map(str, a)))
    r.feed(":data q = h.w")
    r.feed(":compare h.w ; q")
    assert said[0] == "data q bound: w of the solve h" and said[1] == "h.w: w of the solve h"
    assert "w of the solve h" in " ".join(t.get_text() for t in r.last_fig.texts)
    r.feed(":data a = 3")
    assert said[-1] == "data a bound"
    got = told(["h = @[w: [2]] sum((w - [3.0, 4.0])^2)", "h", ":data q = h.w", ":compare h.w ; q"])
    assert "q is w of the solve h." in got[2]["notes"] and "h.w: w of the solve h." in got[3]["notes"], got


BAD = "bad = @[v: R, w: R] (v - 1)^4 + (w - 2)^4 + v^2 w^2\nbad via lbfgs(1)"


@node
@pytest.mark.parametrize("program, ask, value, reads", [
    ("far = @ (?w - 3)^2 + w^2", "far", 1.5, False),
    ("g(w) = 2 w\ng3 = g(3)", "g3", 6, False),
    ("t = +[w: 0..3] w", "t", 6, False),
    ("k = 2 w\n  where w = 5", "k", 10, False),
    ("s = (+[w: 0..3] w) + w", "s", None, True),         # the second w is bad's
    ("s = [+[w: 0..3] w, w]", "s", None, True),
    ("g(w) = 2 w\ns = g(w)", "s", None, True),
    ("m = @[z: R] (z - w)^2", "m", None, True)])
def test_a_stalled_solve_is_named_by_what_reads_it_only(program, ask, value, reads):
    got = told([BAD, program, ask])[2]
    assert not got["error"], got
    assert ("NOT CONVERGED: bad" in " ".join(got["notes"])) == reads, got
    if value is not None:
        np.testing.assert_allclose(got["values"][ask], value, atol=1e-5)


@node
def test_a_dotted_unknown_after_a_binder_of_the_same_name_is_refused():
    got = told([ONE, "y = (+[h: 1..3] h) + h.w", "y"])
    assert all(":data q = h.w" in c["error"] for c in got[1:]), got


@node
def test_a_comparison_says_when_only_one_side_is_not_a_number():
    got = told(["a = [1, 0/0, 3]\nb = [1, 2, 3]\nc = [1, 0/0, 3]", ":compare a ; b", ":compare a ; c"])
    assert "NOT the same: 1 of 3 entries" in " ".join(got[1]["notes"])
    assert "NOT the same" not in " ".join(got[2]["notes"])
    r = prompt("a = [1, 0/0, 3]\nb = [1, 2, 3]")
    said = []
    r.say = lambda *a: said.append(" ".join(map(str, a)))
    r.feed(":compare a ; b")
    assert "NOT the same: 1 of 3" in " ".join(said)


@node
def test_a_landscape_says_when_a_better_point_is_in_view():
    got = run_node(SOLVER + r"""
      const well = "f = @[x: R, y: R] (x^2 - 1)^2 + 0.3 x + y^2\nf via newton start x: ";
      const out = [];
      for (const at of ["1.0", "-1.0"]) {
        const s = seen(), nb = new Notebook([`${well}${at}, y: 0.1`, ":landscape f ; -2..2, -1..1"], { fetchFile: async () => null, exec });
        await nb.run(1, s.hooks);
        out.push(s.notes[0]);
      }
      console.log(JSON.stringify(out));
    """)
    assert got[0].startswith("A lower point is in view") and got[1].startswith("Nothing lower")


@node
def test_a_volume_is_seen_from_outside_and_can_be_turned():
    v = np.random.default_rng(1).normal(size=(6, 6, 6))
    got = run_node(f"""
      import {{ project, axes }} from "{(VIEWER / 'orbit.mjs').as_uri()}";
      import {{ viewsFor }} from "{(VIEWER / 'plots.mjs').as_uri()}";
      const v = Float64Array.from(JSON.parse(process.argv[1]));
      const size = 60, half = Math.hypot(6, 6, 6) / 2;
      // the pixel over the middle of entry (row, col) of the face looked at
      const at = (z) => Array.from({{ length: 36 }}, (_, k) => {{
        const y = 2.5 - Math.floor(k / 6), x = k % 6 - 2.5;
        return z[Math.floor((1 - y / half) / 2 * size) * size + Math.floor((x / half + 1) / 2 * size)];
      }});
      console.log(JSON.stringify({{ views: viewsFor([6, 6, 6], 216), front: at(project(v, [6, 6, 6], 0, 0, size, 0.25)),
        side: at(project(v, [6, 6, 6], Math.PI / 2, 0, size, 0.25)), axes: axes(0.7, -0.3) }}));
    """, json.dumps(v.ravel().tolist()))
    assert "from outside" in got["views"]

    def furthest(a, axis):
        i = np.abs(a).argmax(axis=axis)
        return np.take_along_axis(a, np.expand_dims(i, axis), axis).squeeze(axis)
    # upright is the first index; across is the third, then, a quarter turn on, the second
    np.testing.assert_allclose(np.reshape(got["front"], (6, 6)), furthest(v, 1)[::-1])
    np.testing.assert_allclose(np.reshape(got["side"], (6, 6)), furthest(v, 2)[::-1, ::-1])
    r = np.array(got["axes"])
    np.testing.assert_allclose(r @ r.T, np.eye(3), atol=1e-12)


@node
def test_a_volume_that_is_no_cube_is_seen_right():
    shape = (4, 6, 8)
    v = np.random.default_rng(2).normal(size=shape)
    got = run_node(f"""
      import {{ project }} from "{(VIEWER / 'orbit.mjs').as_uri()}";
      const v = Float64Array.from(JSON.parse(process.argv[1])), shape = [4, 6, 8];
      const size = 120, half = Math.hypot(...shape) / 2;
      const at = (z, rows, cols) => Array.from({{ length: rows * cols }}, (_, k) => {{
        const y = (rows - 1) / 2 - Math.floor(k / cols), x = k % cols - (cols - 1) / 2;
        return z[Math.floor((1 - y / half) / 2 * size) * size + Math.floor((x / half + 1) / 2 * size)];
      }});
      const from = (yaw, pitch) => project(v, shape, yaw, pitch, size, 0.25), turn = Math.PI / 2;
      console.log(JSON.stringify({{ front: at(from(0, 0), 4, 8), side: at(from(turn, 0), 4, 6), above: at(from(0, turn), 6, 8) }}));
    """, json.dumps(v.ravel().tolist()))

    def furthest(axis):
        i = np.abs(v).argmax(axis=axis)
        return np.take_along_axis(v, np.expand_dims(i, axis), axis).squeeze(axis)
    np.testing.assert_allclose(np.reshape(got["front"], (4, 8)), furthest(1)[::-1])
    np.testing.assert_allclose(np.reshape(got["side"], (4, 6)), furthest(2)[::-1, ::-1])
    np.testing.assert_allclose(np.reshape(got["above"], (6, 8)), furthest(0))


def test_the_notebook_offers_the_backends_the_prompt_does():
    def offered(name):
        return re.findall(r'<option value="(cpu|webgpu[^"]*)"', (VIEWER / name).read_text())
    assert offered("notebook.html") == offered("index.html") == ["cpu", "webgpu-f32"]
    assert 'backend: $("backend").value' in (VIEWER / "notebook.mjs").read_text()


def test_a_refresh_from_sel2metal_keeps_what_was_changed_here():
    """index.html, repl.mjs and plots.mjs are copies; README.md beside them
    lists what to carry over."""
    page_, repl, plots = ((VIEWER / n).read_text() for n in ("index.html", "repl.mjs", "plots.mjs"))
    assert 'href="./notebook.html"' in page_ and "canvas.orbit" in page_
    of = re.search(r"\.tensor \.of \{[^}]*\}", page_).group(0)
    assert "nowrap" not in of and "overflow-wrap" in of       # a verdict at the end of a line is not cut
    assert 'from "./live.mjs"' in repl and "openExported(asked, askedKey)" in repl
    assert 'from "./orbit.mjs"' in plots


# ---- the pages themselves ----

# The notebook in a frame, worked as a reader would: two cells run, then the
# first is edited. What each cell says before and after goes in the title.
DRIVE = """<!DOCTYPE html><title>waiting</title><iframe id="f" width="1000" height="800"></iframe>
<script type="module">
const { encode } = await import("./cells.mjs"), f = document.getElementById("f");
f.src = `./notebook.html#cells=${await encode(["N = 3", "f = @[w: R] (w - N)^2", "f"])}`;
const until = async (ok) => { while (!ok()) await new Promise((r) => setTimeout(r, 20)); };
await until(() => f.contentDocument && f.contentDocument.body && f.contentDocument.body.dataset.ready);
const cells = [...f.contentDocument.querySelectorAll(".cell")];
const says = () => cells.map((c) => [c.classList.contains("old"), c.querySelector(".state").textContent]);
for (const c of cells.slice(0, 2)) {
  c.querySelector("button").click();
  await until(() => /^Done/.test(c.querySelector(".state").textContent));
}
const before = says(), area = cells[0].querySelector("textarea");
area.value = "N = 5";
area.dispatchEvent(new f.contentWindow.Event("input", { bubbles: true }));
const after = says();
cells[0].querySelector("button").click();
await until(() => /^Done/.test(cells[0].querySelector(".state").textContent));
document.title = JSON.stringify([before, after, says()]);
</script>"""


@pytest.fixture(scope="module")
def site():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                          ".mjs": "text/javascript", ".wasm": "application/wasm"}

        def log_message(self, *a):
            pass

        def do_GET(self):
            if not self.path.endswith("/drive.html"):
                super().do_GET()
                return
            body = DRIVE.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}/examples/viewer/"
    server.shutdown()
    server.server_close()


def page(url, tmp_path):
    r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-first-run",
                        "--use-mock-keychain", "--password-store=basic",      # never asks for the reader's keychain
                        f"--user-data-dir={tmp_path}", "--virtual-time-budget=15000", "--dump-dom", url],
                       capture_output=True, text=True, timeout=120)
    return re.sub(r"<style>.*?</style>", "", r.stdout, flags=re.S)


@pytest.mark.skipif(CHROME is None, reason="needs Chrome")
def test_a_deep_link_opens_the_tensor_it_names(site, tmp_path):
    whole = page(site + "?ex=orbitals&k=p2.up", tmp_path / "a")
    assert "Viewer: p2.up" in whole and "49 × 49 × 49" in whole and ">from outside<" in whole
    # the end of a key is enough, and an unknown one says what there is
    assert "Viewer: p2.up" in page(site + "?ex=orbitals&k=up", tmp_path / "b")
    wrong = page(site + "?ex=orbitals&k=nothing", tmp_path / "c")
    assert "orbitals exported no tensor called nothing" in wrong and "p2.up" in wrong


@pytest.mark.skipif(CHROME is None, reason="needs Chrome")
def test_a_notebook_link_opens_its_cells_and_runs_nothing(site, tmp_path):
    got = page(site + "notebook.html#lab=physics-by-minimisation%2Flab05-bec&fig=four_boxes&at=2", tmp_path)
    assert got.count('<section class="cell') == 5
    assert "Run to cell 2, where this link was made" in got
    assert "Next: cell 1 of 5" in got and "Done in" not in got


@pytest.mark.skipif(CHROME is None, reason="needs Chrome")
def test_an_edited_cell_and_those_below_it_are_marked_out_of_date(site, tmp_path):
    title = re.search(r"<title>(.*?)</title>", page(site + "drive.html", tmp_path), flags=re.S).group(1)
    before, after, again = json.loads(title.replace("&amp;", "&"))
    assert [old for old, _ in before] == [False, False, False]
    # the cell never run has nothing to be out of date
    assert after == [[True, "Out of date: run it again."]] * 2 + [[False, ""]]
    assert [old for old, _ in again] == [False, True, False]
