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


# ---------------------------------------------------------------- what a solve reads

ON_BAD = "far = @[z: R] (z - v(0.5))^2"
WARN = "NOT CONVERGED -- a stalled iterate, not a solution"


def said_by(r, *lines):
    said = []
    r.say = lambda *a: said.append(" ".join(map(str, a)))
    for ln in lines:
        r.feed(ln)
        r.flush()
    return "\n".join(said)


@pytest.mark.parametrize("block", [
    ON_BAD,
    "h(x) = 2 v(x)\nfar = @[z: R] (z - h(0.5))^2",
    "far = @[z: R] (z - k)^2\n  where k = v(0.5)",
    "mid = @[y: R] (y - v(0.5))^2\nfar = @[z: R] (z - y)^2"])
def test_a_solve_that_reads_a_stalled_solve_says_so(block):
    r = repl(STALL, "bad", block)
    said = said_by(r, "far")
    assert r.last_witness.converged is True
    assert "converged, but reads bad (NOT CONVERGED)" in said and "!! NOT CONVERGED" in said
    assert "but reads bad (NOT CONVERGED)" in words(r.last_fig) and WARN in words(r.last_fig)
    assert "NOT CONVERGED" in r.s.artifacts["far.z"].origin
    for line in (":plot z x ; x=0..1", ":step far.z", ":landscape", ":compare [z, 1] ; [z, 2]"):
        r.last_fig = None
        r.feed(line)
        if r.last_fig is not None:                       # a scalar only prints
            assert WARN in words(r.last_fig), line
    r.feed(":panel p")
    r.feed(":add curve z x ; x=0..1")
    r.feed(":figure")
    assert WARN in words(r.last_fig)


def test_a_solve_is_not_blamed_for_a_name_it_only_binds():
    # `bad` stalls and publishes x; `good` has its own x, and says v in a comment
    r = repl("bad = @[x: R, v: R] (x - 1)^4 + (v - 2)^4 + x^2 v^2\nbad via lbfgs(1)",
             "good = @[u: R -> R] int[x: 0..1] (u(x) - x^2)^2  -- not v\n"
             "good via newton disc u: cheb(6)", "bad", "good")
    assert r.s.run("bad").converged is False
    assert "NOT CONVERGED" not in words(r.last_fig) and "reads" not in words(r.last_fig)


def test_what_a_solve_read_does_not_change_when_another_takes_the_name():
    r = repl("one = @[w: R] (w - 1)^2", "one", "far = @[z: R] (z - w)^2", "far",
             "two = @[w: R, q: R] (w - 1)^4 + (q - 2)^4 + w^2 q^2\ntwo via lbfgs(1)", "two", "far")
    assert r.s.run("two").converged is False
    assert "NOT CONVERGED" not in words(r.last_fig)


def test_a_solve_that_reads_a_fixed_budget_says_so_without_a_warning():
    r = repl(BUDGET, "far = @[z: R] (z - w)^2", "far")
    said = words(r.last_fig)
    assert "converged, but reads fit (no convergence verdict (fixed budget))" in said
    assert "NOT CONVERGED" not in said


def test_a_sweep_counts_a_point_that_reads_a_stalled_solve_as_stalled():
    r = repl(SWEEP, "far = @[y: R] (y - z)^2")
    said = said_by(r, ":follow far a = -1 .. 2 (4)")
    assert "2 converged, 2 not" in said and "reads run" in said
    assert "NOT CONVERGED at 2 of 4" in words(r.last_fig)


def test_refine_says_when_what_it_reads_stalled():
    r = repl(STALL, "far = @[u: R -> R] int[x: 0..1] (u(x) - v(x))^2\n"
             "far via newton disc u: cheb(6)", "far")
    r.feed(":refine far")
    assert WARN in words(r.last_fig)


def test_data_taken_from_a_stalled_solve_keeps_its_verdict():
    r = repl(STALL, "bad")
    r.feed(":data q = bad.v")
    r.feed(":data q2 = data.q")
    for line in (":step data.q", ":step data.q2", ":compare q ; q", ":compare data.q ; q2",
                 ":hist q"):
        r.last_fig = None
        r.feed(line)
        said = words(r.last_fig)
        assert "argmin bad" in said and WARN in said, line
    assert r.s.artifacts["data.q"].origin == "data, from bad (NOT CONVERGED)"
    said = said_by(r, "far = @[z: R] (z - q[0])^2", "far")
    assert "reads bad (NOT CONVERGED)" in said
    # bound again to plain numbers, it claims nothing
    r.s.set_data("q", np.ones(3))
    r.feed(":step data.q")
    assert "CONVERGED" not in words(r.last_fig)


def test_a_dotted_name_belongs_to_that_solve_only():
    r = repl(STALL, "bad", "other = @[v: R -> R] int[x: 0..1] (v(x) - x)^2\n"
             "other via newton disc v: cheb(6)", "other")
    r.feed(":compare bad.v ; bad.v")
    assert "argmin other" not in words(r.last_fig)
    r.feed(":compare other.v ; other.v")
    assert "NOT CONVERGED" not in words(r.last_fig)


def test_compare_prints_what_its_solves_claim():
    r = repl(STALL, "bad")
    said = said_by(r, ":compare bad.v ; bad.v")
    assert "argmin bad" in said and "NOT CONVERGED" in said


def test_a_new_held_figure_forgets_the_earlier_ones_warning():
    r = repl(STALL, "bad", GOOD, "good")
    for line in (":hold on", ":plot v(x) ; x=0..1", ":hold off", ":hold on", ":plot u(x) ; x=0..1"):
        r.feed(line)
    said = words(r.last_fig)
    assert "argmin good" in said and "argmin bad" not in said and "NOT CONVERGED" not in said
