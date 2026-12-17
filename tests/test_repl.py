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
    root = pathlib.Path(sel.__file__).resolve().parent.parent.parent / "examples"
    path = root / "soapfilm" / "soapfilm.sel"
    if not path.exists():
        pytest.skip("sel examples not alongside the install")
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
