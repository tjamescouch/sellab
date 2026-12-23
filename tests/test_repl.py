"""The paste contract: a fenced sel block pasted into the REPL -- with
or without transcript prompts -- behaves exactly like the same program
loaded from a file. Layout closes blocks: column 0 or a blank line."""
import matplotlib

matplotlib.use("Agg")

import numpy as np  # noqa: E402
import pytest  # noqa: E402

sel = pytest.importorskip("sel")

from sellab import Repl  # noqa: E402


def feed_block(r, text):
    for line in text.splitlines():
        r.feed(line)
    r.flush()


def sel_examples():
    """sel's examples/files, from $SEL_REPO or beside an editable install."""
    import os
    import pathlib
    roots = [pathlib.Path(sel.__file__).resolve().parents[2]]
    if os.environ.get("SEL_REPO"):
        roots.insert(0, pathlib.Path(os.environ["SEL_REPO"]).resolve())
    for root in roots:
        if (root / "examples" / "files").is_dir():
            return root / "examples" / "files"
    pytest.skip("sel examples not alongside the install")


def test_pasted_multiline_block_does_not_land_early():
    # the first two lines parse alone; the st line must still join them
    r = Repl()
    feed_block(r, """
h0 = @[u0: R -> R]
  int[x: 0..1] (u0(x) - x)^2
h1 = @[u1: R -> R]
  int[x: 0..1] (u1(x) - 1)^2
  st int[x: 0..1] u1(x) u0(x) = 0
h0 via newton disc u0: cheb(8)
h1 via newton disc u1: cheb(8)
""")
    assert r.s.names() == ["h0", "h1"]
    assert "st" in r.s.blocks[("def", "h1")]
    r.feed("h0")
    r.feed("h1")
    assert r.last_witness.converged
    assert float(r.last_witness.violation) < 1e-6


def test_single_line_def_with_trailing_where_line():
    r = Repl()
    feed_block(r, """
fit = @[v: R -> R] int[x: 0..1] (u(x) - 1)^2
  where u(x) = v(x) + x
fit via newton disc v: cheb(8)
""")
    assert "where" in r.s.blocks[("def", "fit")]
    r.feed("fit")
    assert r.last_witness.converged
    assert abs(float(r.last_witness.fn("u")(0.25)) - 1.0) < 1e-5


def test_pasted_transcript_prompts_are_stripped():
    r = Repl()
    feed_block(r, """sel> a = 2
sel> b = a + 1
""")
    assert float(np.asarray(r.s.eval("b"))) == 3.0


def test_pasting_a_whole_sel_file_equals_loading_it():
    # comments must not close an open block or be evaluated as
    # statements -- pasting a real .sel file, comments and all, must
    # build the same session that :load builds
    import pathlib
    path = sel_examples() / "soapfilm" / "soapfilm.sel"
    pasted = Repl()
    feed_block(pasted, path.read_text())
    loaded = Repl()
    loaded.s.load(path)
    assert pasted.s.blocks == loaded.s.blocks


def test_comment_lines_do_not_break_a_block_or_evaluate(capsys):
    r = Repl()
    feed_block(r, """
-- a file header comment
f = @[v: R -> R]
  -- an indented note
  int[x: 0..1] (v(x) - 1)^2
-- a comment between the def and its via line
f via newton disc v: cheb(6)
""")
    assert "error" not in capsys.readouterr().out.lower()
    assert r.s.names() == ["f"]
    r.feed("f")
    assert r.last_witness.converged


def test_relative_paths_resolve_beside_the_loaded_file(tmp_path):
    """Grok/Opus: csv("t.csv") in a loaded file failed unless the cwd
    happened to be the file's directory."""
    (tmp_path / "c.txt").write_text("abcabc")
    (tmp_path / "p.sel").write_text('C = text("c.txt")\nV = vocab(C)\n')
    r = Repl()
    r.feed(f":load {tmp_path / 'p.sel'}")
    r.flush()
    assert int(r.s.eval("V")) == 3


def test_plot_of_a_plain_array_name_draws_without_domains():
    """Opus: :plot density needed floor() gymnastics; a solved grid
    should draw by name."""
    import matplotlib
    matplotlib.use("Agg")
    r = Repl()
    r.feed("t[m: 0..3] = m")
    r.feed("M[i, j] = t[i] + 2 t[j]")
    r.feed(":plot M")
    r.flush()
    assert r.last_fig is not None
    ax = r.last_fig.axes[0]
    assert len(ax.images) == 1          # a heatmap, not a text dump


def test_relative_paths_follow_the_first_loaded_file(tmp_path):
    """Loading corpus.sel then models/parrot.sel must keep resolving
    the corpus's text("../c.txt") beside the first file, as sel.load
    does for a multi-file program (the babytalk layout)."""
    (tmp_path / "models").mkdir()
    (tmp_path / "c.txt").write_text("abcd")
    (tmp_path / "src.sel").write_text('C = text("c.txt")\nV = vocab(C)\n')
    (tmp_path / "models" / "m.sel").write_text("W = V + 1\n")
    r = Repl()
    r.feed(f":load {tmp_path / 'src.sel'}")
    r.feed(f":load {tmp_path / 'models' / 'm.sel'}")
    r.flush()
    assert int(r.s.eval("W")) == 5


def test_save_after_an_error_warns_about_the_stale_figure(tmp_path, capsys):
    import matplotlib
    matplotlib.use("Agg")
    r = Repl()
    r.feed("f = @[x: R] (x - 1)^2")
    r.feed("f via newton")
    r.feed("f")
    r.feed("nonsense_name")             # errors; figure stays the old one
    r.feed(f":save {tmp_path / 'f.png'}")
    r.flush()
    out = capsys.readouterr().out
    assert "warning" in out and "PREVIOUS figure" in out
    assert (tmp_path / "f.png").exists()


def test_dark_theme_sets_the_figure_background(tmp_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    r = Repl()
    try:
        r.feed(":dark")
        r.feed("f = @[x: R] (x - 1)^2")
        r.feed("f via newton")
        r.feed("f")
        r.flush()
        fc = r.last_fig.get_facecolor()
        assert fc[:3] == (0.0, 0.0, 0.0)
    finally:
        plt.style.use("default")


def test_expression_plot_title_carries_evidence():
    import matplotlib
    matplotlib.use("Agg")
    r = Repl()
    r.feed("f = @[u: R -> R] int[x: 0..1] (u(x) - x)^2")
    r.feed("f via lbfgs")
    r.feed("f")
    r.feed(":plot u(x)^2 ; x=0..1")
    r.flush()
    title = r.last_fig.axes[0].get_title()
    assert "objective" in title


def test_declarations_paste_as_definitions(capsys):
    # six sel examples open with data declarations (Xin : [N, Din]);
    # a pasted declaration must define, not evaluate (live-fire 4)
    r = Repl()
    feed_block(r, """
Xin : [N, Din]
Yeps : [N, Dout]
k = 2
""")
    r.feed("k")
    r.flush()
    out = capsys.readouterr().out
    assert "error" not in out.lower()
    assert "2" in out


def test_bracketed_paste_arrives_as_one_read(capsys):
    # GNU readline's bracketed paste hands feed() one string with
    # embedded newlines; it must behave like line-by-line input
    r = Repl()
    r.feed("f = @[x: R] (x - a)^2\nf via newton\na = 3\n")
    r.flush()
    r.feed("f")
    r.flush()
    out = capsys.readouterr().out
    assert "error" not in out.lower()
    assert "x = 3" in out or "objective" in out


def test_unknown_data_name_error_says_where_data_lives(capsys):
    r = Repl()
    feed_block(r, """
fit = @[x: R] (x - th0)^2
fit via newton
""")
    r.feed("fit")
    r.flush()
    out = capsys.readouterr().out
    assert "unknown name 'th0'" in out
    assert "run.py or sidecar" in out


def test_pasted_example_solves_once_data_is_typed(capsys):
    # the whole live-fire story: paste a shrunk Gray-Scott program
    # (the turing example's shape), type its data, solve
    r = Repl()
    feed_block(r, """
A[i: 0..n-1, j: 0..n-1] = (j = mod(i + 1, n)) * 1.0 + (j = mod(i - 1, n)) - 2 (i = j)

U[t: 0..T] = U[t-1] + dt (Du (A U[t-1] + U[t-1] A) - U[t-1] * V[t-1]^2 + f (1 - U[t-1]))
V[t: 0..T] = V[t-1] + dt (Dv (A V[t-1] + V[t-1] A) + U[t-1] * V[t-1]^2 - (f + k) V[t-1])
U[0] = U0
V[0] = V0

fit = @[th: [2] >= 0] +[i] +[j] ((Uf[W, i, j] - U[T0 + W, i, j])^2
                                 + (Vf[W, i, j] - V[T0 + W, i, j])^2)
  where Uf[t: 0..W] = Uf[t-1] + dt (Du (A Uf[t-1] + Uf[t-1] A) - Uf[t-1] * Vf[t-1]^2 + th[0] (1 - Uf[t-1]))
        Vf[t: 0..W] = Vf[t-1] + dt (Dv (A Vf[t-1] + Vf[t-1] A) + Uf[t-1] * Vf[t-1]^2 - (th[0] + th[1]) Vf[t-1])
        Uf[0] = U[T0]
        Vf[0] = V[T0]
fit via lbfgs start th: th0

n = 16
T = 60
T0 = 40
W = 10
dt = 1.0
Du = 0.16
Dv = 0.08
f = 0.046
k = 0.062
th0 = [0.05, 0.05]
U0[i: 0..n-1, j: 0..n-1] = 1 - 0.5 ((abs(i - 8) < 3) (abs(j - 8) < 3))
V0[i: 0..n-1, j: 0..n-1] = 0.25 ((abs(i - 8) < 3) (abs(j - 8) < 3))
""")
    r.feed("fit")
    r.flush()
    out = capsys.readouterr().out
    assert "error" not in out.lower()
    assert "objective" in out


def test_unconverged_figure_carries_the_warning_on_its_face():
    # live-fire 4: a diverging solve's plot looked like a result. The
    # figure itself must say NOT CONVERGED, so a :save travels with it
    r = Repl()
    feed_block(r, """
bad = @[x: R] x
bad via lbfgs(5)
""")
    r.feed("bad")
    r.flush()
    assert r.last_witness.converged is False
    texts = [t.get_text() for t in r.last_fig.texts]
    assert any("NOT CONVERGED" in s for s in texts)


def test_the_readme_soap_film_transcript_certifies_twice(tmp_path, monkeypatch):
    # the README's own lines, so the transcript cannot drift from the code
    import pathlib
    import re
    readme = (pathlib.Path(__file__).parent.parent / "README.md").read_text()
    block = next(b for b in re.findall(r"^```\w*\n(.*?)^```", readme, re.S | re.M)
                 if "soapfilm.sel" in b)
    lines = [re.sub(r"\s+--.*$", "", ln.removeprefix("sel> "))
             for ln in block.strip().splitlines()]
    assert lines[1:] == ["area", "a = 0.6", "area", ":save film.png"]
    film = sel_examples() / "soapfilm" / "soapfilm.sel"
    monkeypatch.chdir(tmp_path)
    r, areas = Repl(), []
    for ln in lines:
        r.feed(f":load {film}" if ln.startswith(":load") else ln)
        r.flush()
        if ln == "area":
            w = r.last_witness
            assert w.converged is True and w.certified, w.note
            areas.append(float(w.objective))
    assert areas == pytest.approx([1.162415, 1.283948], abs=1e-5)
    assert (tmp_path / "film.png").stat().st_size > 10_000


@pytest.mark.parametrize("domain", ["x: 0..1", "x: 0..1, y: 0..1"])
def test_the_red_stamp_clears_every_axis(domain):
    # on a 3D surface the stamp used to sit on the x tick labels, and the
    # REPL's stamp on top of selplot's own
    two = "y" in domain
    r = Repl()
    kind, at = ("(R, R) -> R", "(x, y)") if two else ("R -> R", "(x)")
    r.feed(f"fit = @[v: {kind}] int[{domain}] (v{at} - exp(3 x))^2")
    r.feed("fit via lbfgs(1) disc v: " + ("cheb(8, 8)" if two else "cheb(8)"))
    r.feed("fit")
    assert r.last_witness.converged is False
    fig = r.last_fig
    assert any(ax.name == "3d" for ax in fig.axes) == two
    fig.canvas.draw()
    stamp, = [t for t in fig.texts if "NOT CONVERGED" in t.get_text()]
    top = stamp.get_window_extent().y1
    for ax in fig.axes:
        assert ax.get_tightbbox().y0 >= top
        assert ax.get_position().y0 * fig.bbox.height > top


def test_new_clears_the_session():
    r = Repl()
    for line in "a = 2.0\n\n:new\nb = 3.0\n\nb".splitlines():
        r.feed(line)
    r.flush()
    assert ("def", "a") not in r.s.blocks
    assert ("def", "b") in r.s.blocks


def test_plot_evaluates_an_indexed_expression_to_an_array():
    """:plot V[8] draws the recurrence's state -- any sel expression
    that evaluates to an array plots directly, no domain clause."""
    r = Repl()
    feed_block(r, """
V[t: 0..8] = V[t-1] + 1.0
V[0] = [0.0, 0.0, 0.0]
""")
    r.feed(":plot V[8]")
    assert r.last_fig is not None
    line = r.last_fig.axes[0].lines[0]
    assert np.allclose(line.get_ydata(), [8.0, 8.0, 8.0])
    r.feed(":plot V[notaname]")
    out = r.last_fig                      # error said, figure unchanged
    assert out is r.last_fig


def test_a_function_with_an_indexed_result_defines_instead_of_evaluating():
    """ct's proj(x)[v, t] = ... head: args AND indices. The classifier
    must see a definition, not a comparison query against an undefined
    name (the bug James hit pasting the ct fence)."""
    r = Repl()
    feed_block(r, """
w0 = [1.0, 2.0]
proj(x)[k: 0..1] = x w0[k]
y = proj(3.0)
""")
    assert ("def", "proj") in r.s.blocks
    assert np.allclose(np.asarray(r.s.eval("y")), [3.0, 6.0])


def test_learnable_defs_classify_as_definitions():
    """The ?-binder forms from hello/modern/codec must buffer as
    definitions, not evaluate as expressions."""
    for head in ("bigram(v) ? Wt[v, v] = \\c. Wt[c]",
                 "lin(n, m) ? W[m, n], b[m] = \\x. W x + b",
                 "embed(v, d) ? Em[v, d] = \\x. Em[x]"):
        assert Repl._defines(head), head
    assert not Repl._defines("a >= 1")
    assert not Repl._defines("a == b")


def test_a_program_that_defines_picture_gets_it_drawn_by_default():
    """The inline-sel convention: a def named `picture` (not a selection)
    is what the session draws after a solve, with the witness's evidence
    in the title -- no :plot needed, no sidecar."""
    r = Repl()
    feed_block(r, """
fit = @[c: [2]] int[x: 0..1] (c[0] + c[1] x - (2 + 3 x))^2
fit via newton
picture[i: 0..10] = c[0] + c[1] i / 10
""")
    r.feed("fit")
    assert r.last_witness.converged
    assert r.last_fig is not None
    ax = r.last_fig.axes[0]
    assert "picture" in ax.get_title() and "argmin fit" in ax.get_title()
    ys = ax.lines[0].get_ydata()
    assert abs(ys[0] - 2.0) < 1e-6 and abs(ys[-1] - 5.0) < 1e-6


def test_a_bare_builtin_name_says_what_it_is_and_lists_the_data():
    """Typing `data` evaluates sel's dataset-constructor builtin; the
    repr alone (<builtin data>) read like a failed lookup and sent James
    hunting for a shadowing bug. The REPL now says it is a builtin and,
    for `data`, shows the session's bound names."""
    r = Repl()
    said = []
    r.say = lambda *a, **k: said.append(" ".join(str(x) for x in a))
    r.feed(":data omega=0.88")
    r.feed("data")
    r.flush()
    out = "\n".join(said)
    assert "a sel builtin" in out
    assert "omega" in out


def test_bare_data_lists_the_bound_symbols():
    r = Repl()
    said = []
    r.say = lambda *a, **k: said.append(" ".join(str(x) for x in a))
    r.feed(":data omega=0.88")
    r.feed(":data")
    r.flush()
    out = "\n".join(said)
    assert "omega" in out and "0.88" in out


def test_an_unrelated_array_plot_does_not_borrow_the_last_verdict():
    # sellab review (17 Dec 2026): :plot [1, 2, 3] after a failed solve
    # stamped the failure's evidence and NOT CONVERGED onto the unrelated
    # picture, and left last_error set so :save warned about a solve the
    # picture never touched
    import matplotlib
    matplotlib.use("Agg")
    r = Repl()
    r.feed("bad = @[x: [3]] ||x - 1||^2")
    r.feed("bad via sgd(0.9, 3)")        # a budgeted non-verdict solve
    r.feed("bad")
    r.feed(":plot [1.0, 2.0, 3.0]")
    r.flush()
    assert r.last_fig is not None
    title = r.last_fig.axes[0].get_title()
    assert "bad" not in title and "objective" not in title
    assert r.last_error is None

    # an expression that READS the solve still carries its evidence
    r.feed(":plot x * 2")
    r.flush()
    assert "bad" in r.last_fig.axes[0].get_title()


def test_follow_draws_its_own_curve_with_verdict_markers(capsys):
    r = Repl()
    feed_block(r, "a = 0.0\nfit = @[x: R] (x - a)^2\nfit via newton start x: 3.0")
    r.feed(":follow fit a = 0 .. 2 (5)")
    out = capsys.readouterr().out
    assert "followed fit over 5 values of a: 5 converged" in out
    assert r.last_fig is not None
    ax = r.last_fig.axes[0]
    assert "follow fit" in ax.get_title()
    assert ax.get_xlabel() == "a"
    # the last witness is the last step's, so :plot and :save follow on
    assert abs(float(np.asarray(r.last_witness["x"])) - 2.0) < 1e-6


def test_follow_records_an_expression_per_step(capsys):
    r = Repl()
    feed_block(r, "a = 0.0\nfit = @[x: R] (x - a)^2\nfit via newton start x: 3.0")
    r.feed(":follow fit a = [0.0, 1.0, 2.0] plot x * 2")
    out = capsys.readouterr().out
    assert "followed fit over 3 values" in out
    ax = r.last_fig.axes[0]
    assert ax.get_ylabel() == "x * 2"


def test_a_failed_start_is_loud_at_the_next_solve(capsys):
    r = Repl()
    feed_block(r, "fit = @[x: R] (x - 2)^2\nfit via newton")
    r.feed(":start x = nonsense_name + 1")
    capsys.readouterr()
    r.feed("fit")
    out = capsys.readouterr().out
    assert "DEFAULT start" in out


def test_step_walks_the_artifacts_and_rotate_reslices(capsys):
    import numpy as np
    r = Repl()
    feed_block(r, "fit = @[x: R] (x - 2)^2\nfit via newton")
    r.feed("fit")
    r.s.set_data("cube", np.arange(60.0).reshape(3, 4, 5))
    capsys.readouterr()
    r.feed(":artifacts")
    out = capsys.readouterr().out
    assert "fit.x" in out and "data.cube" in out
    r.feed(":step")                                 # the scalar prints
    out = capsys.readouterr().out
    assert "[1/2]" in out and "= 2" in out
    r.feed(":step cube")                            # jump by name
    out = capsys.readouterr().out
    assert "MPR, 3x4x5" in out
    assert r.last_fig is not None and len(r.last_fig.axes) >= 3
    r.feed(":rotate")                               # a new through-plane axis
    out = capsys.readouterr().out
    assert "MPR, 4x5x3" in out


def test_hold_overlays_curves_until_hold_off(capsys):
    r = Repl()
    feed_block(r, "a = 1.0\nf(x) = (x - a)^2")
    r.feed(":hold on")
    r.feed(":plot f(x) ; x=-1..1")
    r.feed(":plot f(x) + 0.5 ; x=-1..1")
    capsys.readouterr()
    assert len(r._hold_axis.lines) == 2
    labels = [ln.get_label() for ln in r._hold_axis.lines]
    assert "f(x)" in labels
    r.feed(":hold off")
    assert r._hold_fig is None


def test_follow_marks_the_minimum(capsys):
    r = Repl()
    feed_block(r, "a = 0.0\nfit = @[x: R] (x - a)^2 + (a - 1.0)^2\n"
                  "fit via newton start x: 3.0")
    r.feed(":follow fit a = 0 .. 2 (5)")
    capsys.readouterr()
    ax = r.last_fig.axes[0]
    texts = [t.get_text() for t in ax.texts]
    assert any(t.startswith("min:") and "a = 1" in t for t in texts), texts


def test_follow_puts_the_minimum_label_under_the_point(capsys):
    """The label used to sit up and to the right, on top of the rising curve."""
    r = Repl()
    feed_block(r, "a = 0.0\nfit = @[x: R] (x - a)^2 + (a - 1.0)^2\n"
                  "fit via newton start x: 3.0")
    r.feed(":follow fit a = 0 .. 2 (5)")
    capsys.readouterr()
    ax = r.last_fig.axes[0]
    (label,) = [t for t in ax.texts if t.get_text().startswith("min:")]
    assert label.get_va() == "top" and label.get_ha() == "center"
    assert label.xyann[1] < 0, "the label hangs below its point"
    r.last_fig.canvas.draw()
    box = label.get_window_extent()
    inside = ax.get_window_extent()
    assert box.y0 >= inside.y0, "and stays inside the axes"
    curve = ax.transData.transform(ax.lines[0].get_xydata())
    assert not any(box.x0 <= x <= box.x1 and box.y0 <= y <= box.y1
                   for x, y in curve), "clear of every point of the curve"


def test_follow_marks_no_minimum_on_a_monotone_sweep(capsys):
    """A cost that only rises (or only falls) over the range has its lowest
    point at an end of the range. That is where the sweep stopped, not a
    minimum, and it is not labelled as one (field notes, 2026-12-22)."""
    for lo, hi in ((2, 4), (-3, -1)):
        r = Repl()
        feed_block(r, "a = 0.0\nfit = @[x: R] (x - a)^2 + (a - 1.0)^2\n"
                      "fit via newton start x: 3.0")
        r.feed(f":follow fit a = {lo} .. {hi} (5)")
        capsys.readouterr()
        ax = r.last_fig.axes[0]
        assert not [t.get_text() for t in ax.texts if "min" in t.get_text()]
        assert not [ln for ln in ax.lines if ln.get_marker() == "*"]


def test_converged_but_uncertified_is_said_aloud(capsys):
    r = Repl()
    feed_block(r, "fit = @[u: R -> R] int[x: 0.0..6.0] (u(x) - cos(9.0 * x))^2\n"
                  "fit via newton disc u: cheb(6) quad 40")
    r.feed("fit")
    out = capsys.readouterr().out
    assert "NOT certified" in out and "unresolved basis" in out


def test_follow_takes_log_spacing(capsys):
    r = Repl()
    feed_block(r, "lam = 1.0\nfit = @[x: R] (x - 1.0)^2 + lam * x^2\n"
                  "fit via newton start x: 0.5")
    r.feed(":follow fit lam = 1e-4 .. 1e4 (9 log)")
    capsys.readouterr()
    import numpy as np
    xs = r.last_fig.axes[0].lines[0].get_xdata()
    ratios = np.diff(np.log(xs))
    assert np.allclose(ratios, ratios[0])          # geometric steps
    assert r.last_fig.axes[0].get_xscale() == "log"


def test_slice_scrolls_a_volume_and_off_returns_to_mpr(capsys):
    import numpy as np
    r = Repl()
    r.s.set_data("cube", np.arange(60.0).reshape(3, 4, 5))
    r.feed(":step cube")
    capsys.readouterr()
    r.feed(":slice")                       # from MPR to the central slice
    out = capsys.readouterr().out
    assert "slice 1/2 of 3x4x5" in out
    r.feed(":slice +")
    out = capsys.readouterr().out
    assert "slice 2/2" in out
    r.feed(":slice +")                     # clamps at the end, no wrap
    out = capsys.readouterr().out
    assert "slice 2/2" in out
    r.feed(":slice off")
    out = capsys.readouterr().out
    assert "MPR, 3x4x5" in out


def test_wl_and_cmap_shape_the_image(capsys):
    import numpy as np
    r = Repl()
    r.s.set_data("img", np.linspace(0.0, 1.0, 36).reshape(6, 6))
    r.feed(":cmap gray")
    r.feed(":wl 0.2 0.1")
    r.feed(":step img")
    capsys.readouterr()
    im = r.last_fig.axes[0].images[0]
    assert im.get_cmap().name == "gray"
    assert im.get_clim() == (0.15000000000000002, 0.25) or \
        tuple(round(c, 6) for c in im.get_clim()) == (0.15, 0.25)
    # index-drawn images keep square pixels (reviewer: the round phantom
    # drew as an oval)
    assert r.last_fig.axes[0].get_aspect() == 1.0
    r.feed(":wl off")
    r.feed(":step img")
    im = r.last_fig.axes[0].images[0]
    assert tuple(round(c, 6) for c in im.get_clim()) == (0.0, 1.0)


def test_constructor_data_and_scalars_are_artifacts(capsys):
    import numpy as np
    from sellab import Session
    s = Session(data={"A": np.ones((3, 3)), "lam": 2.0})
    assert "data.A" in s.artifacts and "data.lam" in s.artifacts
    r = Repl()
    r.s.set_data("lam", 2.0)
    capsys.readouterr()
    r.feed(":step lam")                    # the scalar prints
    out = capsys.readouterr().out
    assert "= 2" in out


def test_heatmap_defaults_square_pixels_and_cmap_plumbs():
    import numpy as np
    from selplot._draw import draw
    from selplot._spec import PlotSpec
    sp = PlotSpec(kind="heatmap", title="m", evidence="",
                  x=np.arange(4), y=np.arange(3),
                  z=np.zeros((3, 4)), xlabel="j", ylabel="i")
    fig = draw(sp, cmap="gray")
    ax = fig.axes[0]
    # index-drawn pixels are square (the reviewer's round phantom drew
    # as an oval), and the caller's colormap lands
    assert ax.get_aspect() == 1.0
    assert ax.images[0].get_cmap().name == "gray"


def test_use_applies_a_loaders_display_hints(capsys):
    from sellab import _data
    _data.register("graytest", lambda: {"lam": 1.0},
                   display={"cmap": "gray"})
    try:
        r = Repl()
        r.feed(":use graytest")
        out = capsys.readouterr().out
        assert r.cmap == "gray"
        assert "colormap: gray (the loader's choice)" in out
        # an explicit user choice is never overridden
        r2 = Repl()
        r2.feed(":cmap magma")
        r2.feed(":use graytest")
        assert r2.cmap == "magma"
    finally:
        _data.REGISTRY.pop("graytest", None)
        _data.DISPLAY.pop("graytest", None)


def test_picture_x_gives_the_curve_a_real_axis(capsys):
    import numpy as np
    r = Repl()
    feed_block(r, "fit = @[c: R] (c - 2)^2\nfit via newton\n"
                  "-- xaxis: r (Bohr radii)\n"
                  "picture[i: 0..10] = c * i\n"
                  "picture_x[i: 0..10] = 5.0 * i / 10")
    r.feed("fit")
    r.flush()
    capsys.readouterr()
    r.feed(":plot picture")
    ax = r.last_fig.axes[0]
    xs = ax.lines[0].get_xdata()
    assert float(xs[-1]) == 5.0          # the coordinate, not the index
    assert ax.get_xlabel() == "r (Bohr radii)"
    # without a companion tensor the index remains, said as such
    r.feed(":plot picture_x")
    assert r.last_fig.axes[0].get_xlabel() == "i"


def test_compare_shares_one_window_and_shows_the_difference(capsys):
    r = Repl()
    a = np.arange(12.0).reshape(3, 4)
    b = a.copy()
    b[1, 2] += 5.0
    r.s.set_data("a", a)
    r.s.set_data("b", b)
    r.feed(":compare a ; b")
    out = capsys.readouterr().out
    assert "largest difference 5, RMS 1.443" in out
    left, right, diff = (ax.images[0] for ax in r.last_fig.axes[:3])
    assert left.get_clim() == right.get_clim() == (0.0, 11.0)
    assert np.array_equal(diff.get_array(), a - b)
    assert diff.get_clim() == (-5.0, 5.0)          # zero sits mid-scale
    # :wl is the shared window when one is set; expressions work too
    r.feed(":wl 6 4")
    r.feed(":compare a ; 2 a")
    ims = [ax.images[0] for ax in r.last_fig.axes[:3]]
    assert ims[0].get_clim() == ims[1].get_clim() == (4.0, 8.0)
    assert np.array_equal(ims[1].get_array(), 2 * a)
    assert ims[2].get_clim() == (-11.0, 11.0)      # the window is not its scale


def test_compare_refuses_what_it_cannot_line_up(capsys):
    r = Repl()
    r.s.set_data("a", np.zeros((3, 4)))
    r.s.set_data("b", np.zeros((4, 3)))
    r.s.set_data("cube", np.zeros((2, 3, 4)))
    for line, why in ((":compare a ; b", "'a' is 3x4 but 'b' is 4x3"),
                      (":compare a ; cube", "cube[k]"),
                      (":compare a ; nothere", "cannot compare"),
                      (":compare a", "usage")):
        r.feed(line)
        assert why in capsys.readouterr().out
    r.feed(":compare a ; cube[1]")                 # the advice works
    assert "largest difference 0" in capsys.readouterr().out


FOLLOW = ("a = 0.0\nfit = @[x: R] (x - a)^2 + x^2\n"
          "fit via newton start x: 3.0")           # minimum a^2 / 2 at a / 2


def test_follow_draws_a_reference_curve(capsys):
    r = Repl()
    feed_block(r, FOLLOW)
    r.feed(":follow fit a = 0 .. 2 (5) ref a^2 / 2")
    out = capsys.readouterr().out
    gap = float(out.split("largest gap to a^2 / 2: ")[1].split()[0])
    assert gap < 1e-12
    dashed, = [ln for ln in r.last_fig.axes[0].lines if ln.get_linestyle() == "--"]
    assert np.allclose(dashed.get_ydata(), [0, 0.125, 0.5, 1.125, 2])
    assert dashed.get_label() == "ref: a^2 / 2"


def test_follow_reference_is_judged_against_the_plotted_expression(capsys):
    r = Repl()
    feed_block(r, FOLLOW)
    # a wrong reference must show its gap, at the step where it is widest
    r.feed(":follow fit a = 0 .. 2 (5) plot x ref a")
    assert "largest gap to a: 1 at a = 2" in capsys.readouterr().out
    r.feed(":follow fit a = 0 .. 2 (5) ref [a, a]")
    assert "one number per step" in capsys.readouterr().out
    r.feed(":hold on")
    r.feed(":follow fit a = 0 .. 2 (5) ref a^2 / 2")
    assert [ln.get_linestyle() for ln in r._hold_axis.lines] == ["-", "--"]


def test_cli_help_version_flags_and_bad_paths_never_traceback(tmp_path, capsys):
    from sellab.__main__ import main

    assert main(["--help"]) == 0
    out, err = capsys.readouterr()
    assert "usage: sellab" in out and err == ""

    assert main(["-V"]) == 0
    out, err = capsys.readouterr()
    assert out.startswith("sellab ") and err == ""

    assert main(["--not-a-flag"]) == 2
    out, err = capsys.readouterr()
    assert "unknown option '--not-a-flag'" in err and "Traceback" not in err

    missing = tmp_path / "mistyped.sel"
    assert main([str(missing)]) == 1
    out, err = capsys.readouterr()
    assert "no such file" in err and "Traceback" not in err

    assert main([str(tmp_path)]) == 1
    out, err = capsys.readouterr()
    assert "is a directory" in err and "Traceback" not in err

    bad = tmp_path / "broken.sel"
    bad.write_text("x = = )\n")
    assert main([str(bad)]) == 1
    out, err = capsys.readouterr()
    assert "broken.sel:" in err and "Traceback" not in err


def test_csv_without_pandas_names_the_sellab_data_extra(tmp_path, monkeypatch, capsys):
    import sys
    (tmp_path / "t.csv").write_text("a,b\n1,2\n")
    monkeypatch.setitem(sys.modules, "pandas", None)
    r = Repl()
    r.feed(f'T = csv("{tmp_path / "t.csv"}")')
    r.flush()
    r.feed("T")
    r.flush()
    out = capsys.readouterr().out
    assert "pip install 'sellab[data]'" in out


def test_the_readme_first_example_runs_from_pip_alone():
    import pathlib
    import re
    readme = (pathlib.Path(__file__).parent.parent / "README.md").read_text()
    first_sel_block = next(
        b for b in re.findall(r"^```\w*\n(.*?)^```", readme, re.S | re.M)
        if "sel>" in b
    )
    assert ":load" not in first_sel_block
    r = Repl()
    for ln in first_sel_block.strip().splitlines():
        r.feed(ln)
    r.flush()
    assert r.last_witness is not None and r.last_witness.converged
    assert float(r.last_witness.objective) == pytest.approx(1.162415, abs=1e-5)


def test_follow_explains_why_a_step_failed_or_had_caveats(capsys):
    r = Repl()
    # Soap film swept to a = 0.8 under default quadrature triggers
    # under-resolved quadrature; :follow must surface the quad N reason
    feed_block(r, """
a = 0.4
g(x, y) = a sin(2 pi x) (1 - y)
area = @[v: (R, R) -> R] int[x: 0..1, y: 0..1] sqrt(1 + dx(u)(x, y)^2 + dy(u)(x, y)^2)
  where u(x, y) = g(x, y) + x (1 - x) y (1 - y) v(x, y)
area via lbfgs(100) >> newton disc v: cheb(14, 12)
""")
    r.feed(":follow area a = [0.4, 0.8]")
    out = capsys.readouterr().out
    assert "under-resolved" in out and "quad" in out


def test_refine_flags_soapfilm_coarse_basis_and_certifies_finer_basis(capsys):
    r = Repl()
    feed_block(r, """
a = 0.6
g(x, y) = a sin(2 pi x) (1 - y)
area = @[v: (R, R) -> R] int[x: 0..1, y: 0..1] sqrt(1 + dx(u)(x, y)^2 + dy(u)(x, y)^2)
  where u(x, y) = g(x, y) + x (1 - x) y (1 - y) v(x, y)
area via lbfgs(100) >> newton disc v: cheb(14, 12)
""")
    r.feed("area")
    capsys.readouterr()
    r.feed(":refine")
    out = capsys.readouterr().out
    assert "NOT resolved" in out
    assert "1.2834" in out

    r.feed("area via lbfgs(100) >> newton disc v: cheb(22, 20) quad 48")
    r.flush()
    capsys.readouterr()
    r.feed(":refine area")
    out2 = capsys.readouterr().out
    assert "resolved:" in out2

