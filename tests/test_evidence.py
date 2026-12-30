"""Every figure drawn from a solve says what the solve claims, however the
figure was asked for, and nothing claims more than the solver did."""
import matplotlib

matplotlib.use("Agg")

import numpy as np  # noqa: E402
import pytest  # noqa: E402

pytest.importorskip("sel")

import selplot  # noqa: E402
from sellab import Repl, Session  # noqa: E402

GOOD = "good = @[u: R -> R] int[x: 0..1] (u(x) - x^2)^2\ngood via newton disc u: cheb(6)"
STALL = "bad = @[v: R -> R] int[x: 0..1] (v(x) - exp(3 x))^2\nbad via lbfgs(1) disc v: cheb(8)"
BUDGET = "a = 1.0\nfit = @[w: R] (w - a)^2\nfit via adam(0.1, 5)"
CAVEAT = "loose = @[u: R -> R] int[x: 0..1] (u(x) - sin(60 x))^2\nloose via newton disc u: cheb(6)"
SWEEP = "a = 1.0\nrun = @[z: R] a z^2 - z\nrun via newton start z: 0.0"     # stalls for a < 0


def repl(*blocks):
    r = Repl()
    for b in blocks:
        for ln in b.splitlines():
            r.feed(ln)
        r.flush()
    return r


def words(fig):
    texts = list(fig.texts) + [ax.title for ax in fig.axes]
    if fig._suptitle is not None:
        texts.append(fig._suptitle)
    if fig._supxlabel is not None:
        texts.append(fig._supxlabel)
    return " ".join(" ".join(t.get_text().split()) for t in texts)


# ---------------------------------------------------------------- the verdict

def test_the_stall_warning_has_one_wording():
    want = "NOT CONVERGED -- a stalled iterate, not a solution"
    r = repl(STALL, "bad")
    assert want in words(r.last_fig)
    r.feed(":landscape")
    assert want in words(r.last_fig)


def test_a_caveat_is_in_the_figure_title():
    r = repl(CAVEAT, "loose")
    w = r.last_witness
    assert w.converged is True and w.caveats
    said = words(r.last_fig)
    assert "converged but NOT certified" in said and w.caveats[0] in said
    assert w.caveats[0] in r.s.artifacts["loose.u"].origin


@pytest.mark.parametrize("via", ["grid(50)", "nelder"])
def test_a_verdict_is_a_plain_boolean(via):
    s = Session()
    s.define(f"fit = @[w: R] (w - 0.3)^2\nfit via {via}")
    assert s.run("fit").converged is True


def test_a_fixed_budget_is_neither_a_pass_nor_a_failure():
    r = repl(BUDGET, "fit")
    assert r.last_witness.converged is None
    origin = r.s.artifacts["fit.w"].origin
    assert "NOT" not in origin and "no convergence verdict" in origin
    r.feed(":add follow fit a = 1 .. 3 (3)")
    r.feed(":figure")
    said = words(r.last_fig)
    assert "3 of 3 converged" not in said and "NOT CONVERGED" not in said
    assert "3 of 3 with no convergence verdict" in said


def test_the_figure_of_a_partly_stalled_sweep_counts_each_verdict():
    r = repl(SWEEP)
    r.feed(":add follow run a = -1 .. 2 (4)")
    r.feed(":figure")
    said = words(r.last_fig)
    assert "2 of 4 converged, 2 NOT CONVERGED" in said


# ---------------------------------------------------------------- every route

def test_plot_of_an_earlier_solves_function_carries_that_solve():
    r = repl(STALL, "bad", GOOD, "good")
    r.feed(":plot v")
    said = words(r.last_fig)
    assert "argmin bad" in said and "NOT CONVERGED" in said
    r.feed(":plot u")
    said = words(r.last_fig)
    assert "argmin good" in said and "NOT CONVERGED" not in said


def test_plot_of_an_expression_names_every_solve_it_reads():
    r = repl(STALL, "bad", GOOD, "good")
    r.feed(":plot u(x) - v(x) ; x=0..1")
    said = words(r.last_fig)
    assert "argmin bad" in said and "argmin good" in said and "NOT CONVERGED" in said


def test_plot_through_a_definition_carries_the_solve():
    r = repl(STALL, "h(x) = 2 v(x)", "bad", GOOD, "good")
    r.feed(":plot h(x) ; x=0..1")
    assert "argmin bad" in words(r.last_fig)
    r.feed(":plot sin(x) ; x=0..1")
    said = words(r.last_fig)
    assert "argmin" not in said and "converged" not in said.lower()


def test_a_plots_own_variable_is_not_an_unknown():
    r = repl("fit = @[x: R] (x - 1)^2", "fit")
    r.feed(":plot x^2 ; x=0..1")
    assert "argmin" not in words(r.last_fig)


def test_held_axes_carry_evidence_and_warning():
    r = repl(GOOD, "good", STALL, "bad")
    r.feed(":hold on")
    r.feed(":plot u(x) ; x=0..1")
    said = words(r.last_fig)
    assert "argmin good" in said and "NOT CONVERGED" not in said
    r.feed(":plot v(x) ; x=0..1")
    said = words(r.last_fig)
    assert "argmin good" in said and "argmin bad" in said
    assert "NOT CONVERGED -- a stalled iterate, not a solution" in said
    r.feed(":plot u(x) + 1 ; x=0..1")                    # the warning stays
    assert "NOT CONVERGED -- a stalled iterate" in words(r.last_fig)


def test_a_held_sweep_carries_evidence_and_warning():
    r = repl(SWEEP)
    r.feed(":hold on")
    r.feed(":follow run a = -1 .. 2 (4)")
    said = words(r.last_fig)
    assert "2 of 4 converged" in said and "NOT CONVERGED at 2 of 4" in said


def test_an_artifact_of_a_stalled_solve_says_so_on_the_figure():
    r = repl(STALL, "bad")
    r.feed(":step")
    said = words(r.last_fig)
    assert "argmin bad" in said and "NOT CONVERGED" in said


def test_refine_says_when_a_level_stalled():
    r = repl(STALL)
    r.feed(":refine bad")
    assert "NOT CONVERGED" in words(r.last_fig)


def test_describe_keeps_the_caveats():
    s = Session()
    s.define(CAVEAT)
    e = selplot.describe(s.run("loose")).evidence
    assert e.caveats and e.caveats[0] in e.line() and not e.warn


# ---------------------------------------------------------------- fixed point

def test_only_sel2rtls_own_refusal_is_a_refusal(monkeypatch):
    sl = pytest.importorskip("sel2rtl.slice")
    s = Session()
    s.define("acc(d) = x\n  where x[t: 0..4] = x[t-1] + d[t-1]\n        x[0] = 0")
    s.set_data("d", np.zeros(4))

    def crash(*a, **k):
        raise KeyError("a bug in the build")
    monkeypatch.setattr(sl, "build", crash)
    with pytest.raises(KeyError):
        s.fixed("acc(d)", "Q8.8")
    assert not s._fixed_runs

    def refuse(*a, **k):
        raise sl.Refuse("does not fit")
    monkeypatch.setattr(sl, "build", refuse)
    run = s.fixed("acc(d)", "Q8.8")
    assert run.is_refused and "does not fit" in run.message
