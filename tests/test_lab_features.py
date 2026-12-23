"""Tests for Lab 00 sellab improvements:
- :compare on 1-D curves
- :add path and :add points with [x, y] and `y vs x` coordinates
- Session.run clear error on non-selections
- sel2rtl *_traces.npz loader & index-0 alignment
- recurrence `where`-register capture (e.g. `y` from `rosen(d)`)
- :fixed single builds and format sweeps (live when sel2rtl is importable,
  plus graceful ImportError when it is not)
"""
import importlib.util
import json
import pathlib
import sys

import matplotlib
import numpy as np
import pytest

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import sellab
from sellab._fixed import FixedRun, parse_fixed_command, parse_qformat
from sellab._image import compare

ROOT = pathlib.Path(__file__).resolve().parent.parent
LAB00 = ROOT / "courses" / "fixed-point-hardware" / "lab00-rosenbrock"
HANDOUTS = LAB00 / "handouts"


# --------------------------------------------------------------- Step 1 fixes

def test_compare_accepts_rank1_curves_and_reports_difference():
    a = np.linspace(0.0, 1.0, 50)
    b = a + 0.05 * np.sin(np.linspace(0.0, np.pi, 50))
    fig, msg = compare(a, b, names=("fixed", "float"))
    try:
        assert len(fig.axes) == 2
        assert "50 points" in msg
        assert "largest difference" in msg and "RMS" in msg
    finally:
        plt.close(fig)


def test_compare_refuses_mismatched_lengths_and_mixed_ranks():
    with pytest.raises(ValueError, match="length 5.*length 6"):
        compare(np.zeros(5), np.zeros(6), names=("a", "b"))
    with pytest.raises(ValueError, match="rank 1.*rank 2"):
        compare(np.zeros(5), np.zeros((5, 5)), names=("a", "b"))


def test_path_and_points_accept_coord_pairs_and_vs_and_refuse_bad_shapes():
    r = sellab.Repl()
    r.s.set_data("xs", np.linspace(0.0, 1.0, 12))
    r.s.set_data("ys", np.linspace(0.0, 1.0, 12) ** 2)
    r.s.set_data("bad", np.zeros((4, 5)))

    r.feed(":panel p ; x ; y")
    r.feed(":add path [xs, ys] ; as pair")
    r.feed(":add path ys vs xs ; as vs_path")
    r.feed(":add points [xs, ys] ; as pts")
    r.feed(":add points ys vs xs ; as vs_pts")
    assert len(r._build.panels[0].layers) == 4
    for la in r._build.panels[0].layers:
        assert len(la.x) == 12 and len(la.y) == 12
    r.feed(":figure")
    assert r.last_fig is not None and r.last_error is None
    plt.close(r.last_fig)

    # bad shape must be refused, not silently sliced into 2 dots
    r.feed(":panel bad ; x ; y")
    r.feed(":add points bad")
    assert len(r._build.panels[0].layers) == 0


def test_session_run_on_non_selection_gives_plain_message():
    s = sellab.Session()
    s.define("f(x) = x^2 + 1")
    s.define("k = 3")
    with pytest.raises(ValueError, match="not a selection"):
        s.run("f")
    with pytest.raises(ValueError, match="not a selection"):
        s.run("k")
    with pytest.raises(ValueError, match="unknown selection"):
        s.run("does_not_exist")


# ------------------------------------------------------- Step 2 trace loader

def test_trace_loader_binds_aligned_arrays_and_reports_index0_convention():
    s = sellab.Session()
    s.load(str(HANDOUTS / "rosen.sel"))
    s.define("d[t: 0..N-1] = 0")
    bound, starts = s.use(str(HANDOUTS))
    assert starts == []
    assert "x16" in bound and "x_q8_16" in bound and "y16" in bound and "float_x" in bound
    assert "index 0 = initial value" in s._last_use_note

    flt = np.asarray(s.eval("rosen(d)"))
    x16 = np.asarray(s.eval("x16"))
    assert flt.shape == x16.shape == (4001,)
    assert x16[0] == pytest.approx(flt[0], abs=1e-12)
    assert float(np.max(np.abs(x16 - flt))) == pytest.approx(0.00138723, abs=1e-6)


# --------------------------------------------------- Step 5 register capture

def test_recurrence_where_registers_become_reachable_after_eval():
    s = sellab.Session()
    s.load(str(HANDOUTS / "rosen.sel"))
    s.define("d[t: 0..N-1] = 0")
    regs = s.registers("rosen(d)")
    assert set(regs) >= {"x", "y"}
    y = np.asarray(s.eval("y"))
    assert y.shape == (4001,)
    assert y[0] == pytest.approx(1.0)
    assert y[-1] == pytest.approx(1.0, abs=1e-4)
    assert "rosen.y" in s.artifacts


# ----------------------------------------------- Step 4 :fixed & format sweep

def test_parse_fixed_command_single_and_sweep():
    assert parse_qformat("Q8.16") == (24, 16)
    s1 = parse_fixed_command("rosen(d) Q8.16 bound=0.05")
    assert s1 == {"kind": "single", "call": "rosen(d)", "fmt": "Q8.16",
                  "bound": 0.05, "register": None}
    sw = parse_fixed_command("rosen(d) frac=12..28 (9) plot stall(x) ref 919 + 220 (frac - 12)")
    assert sw["kind"] == "sweep"
    assert sw["fracs"] == [12, 14, 16, 18, 20, 22, 24, 26, 28]
    assert sw["metric"] == "stall" and sw["register"] == "x"
    assert sw["ref"] == "919 + 220 (frac - 12)"


def test_fixed_gives_clear_error_when_sel2rtl_missing(monkeypatch):
    monkeypatch.setitem(sys.modules, "sel2rtl", None)
    monkeypatch.setitem(sys.modules, "sel2rtl.slice", None)
    s = sellab.Session()
    s.define("f(d) = x\n  where x[t: 0..4] = d[t-1]\n        x[0] = 0")
    s.set_data("d", np.zeros(4))
    with pytest.raises(ImportError, match="sellab\\[rtl\\]"):
        s.fixed("f(d)", "Q8.16")


@pytest.mark.skipif(
    importlib.util.find_spec("sel2rtl") is None,
    reason="sel2rtl optional extra not installed",
)
def test_fixed_single_refused_and_sweep_live():
    r = sellab.Repl()
    r.feed(f":load {HANDOUTS / 'rosen.sel'}")
    r.feed("d[t: 0..N-1] = 0")
    r.flush()

    refused = r.s.fixed("rosen(d)", "Q6.10")
    assert refused.is_refused and "does not fit" in refused.message

    built = r.s.fixed("rosen(d)", "Q8.16")
    assert not built.is_refused
    assert built.stalled["x"] == 1786
    assert "rosen@Q8.16.x" in r.s.artifacts

    sw = r.s.fixed_sweep("rosen(d)", [12, 16, 20, 24, 28],
                         metric="stall", ref="919 + 220 (frac - 12)")
    ys, ok, beyond = sw.values()
    assert ys[:4] == [919.0, 1786.0, 2666.0, 3545.0]
    assert all(ok) and beyond == [False, False, False, False, True]
    assert sw.refs[0] == pytest.approx(919.0)
