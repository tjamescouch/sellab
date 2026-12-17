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
