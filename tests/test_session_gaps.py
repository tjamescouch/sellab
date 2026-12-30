"""A refused change leaves the session as it was, and a sweep or a check
that cannot be done says so before it moves anything."""
import matplotlib

matplotlib.use("Agg")

import numpy as np  # noqa: E402
import pytest  # noqa: E402

pytest.importorskip("sel")

from sellab import Repl, Session  # noqa: E402

CHAIN = """a = 1
fit = @[w: R] (w - a)^2
far = @[z: R] (z - 2 w)^2"""


def solved():
    s = Session()
    s.define(CHAIN)
    s.run("far")
    return s, dict(s.blocks), list(s.order), dict(s._witnesses)


def unchanged(s, blocks, order, witnesses):
    assert s.blocks == blocks and s.order == order
    assert set(s._witnesses) == set(witnesses)
    assert all(s._witnesses[k] is w for k, w in witnesses.items())
    assert float(s.eval("z")) == pytest.approx(2.0, abs=1e-6)


BROKEN = ["a = (1 +", "fit = @[w: R] (w -", "b = 3\na = (1 +", "a = 5\nb = (1 +",
          "fit via newton disc", "where q = (1 +"]


@pytest.mark.parametrize("block", BROKEN)
@pytest.mark.parametrize("how", ["define", "try_define"])
def test_a_block_that_does_not_parse_changes_nothing(how, block):
    s, *before = solved()
    with pytest.raises(Exception):
        getattr(s, how)(block)
    unchanged(s, *before)


def test_a_file_that_does_not_parse_changes_nothing(tmp_path):
    s, *before = solved()
    path = tmp_path / "bad.sel"
    path.write_text("a = 7\nb = 2\nc = (1 +\n")
    with pytest.raises(Exception):
        s.load(path)
    unchanged(s, *before)
    assert s.base_dir is None


def test_a_name_defined_later_is_still_accepted_by_define():
    s = Session()
    s.define("b = a + 1")
    s.define("a = 1")
    assert ("def", "b") in s.blocks


def test_a_broken_line_at_the_prompt_keeps_the_answer(capsys):
    r = Repl()
    for line in ["a = 1", "fit = @[w: R] (w - a)^2", "", "fit", "a = (1 +", ""]:
        r.feed(line)
    assert "error" in capsys.readouterr().out
    assert "fit" in r.s._witnesses and r.s.blocks[("def", "a")] == "a = 1"


@pytest.mark.parametrize("ref", ["[a, 2 a]", "[w, w]"])
@pytest.mark.parametrize("bound", [False, True])
def test_a_reference_that_is_not_one_number_is_refused_before_the_sweep(ref, bound):
    s = Session(data={"a": 1.0} if bound else None)
    s.define("fit = @[w: R] (w - a)^2" if bound else "a = 1\nfit = @[w: R] (w - a)^2")
    w = s.run("fit")
    arts, blocks = dict(s.artifacts), dict(s.blocks)
    with pytest.raises(ValueError, match="one number per step"):
        s.follow("fit", "a", [3.0, 4.0], ref=ref)
    assert s.blocks == blocks and s.artifacts == arts
    assert s._witnesses == {"fit": w}
    assert float(s.eval("a")) == 1.0 and float(s.eval("w")) == pytest.approx(1.0, abs=1e-6)


@pytest.mark.parametrize("cmd", [":follow", ":add follow"])
@pytest.mark.parametrize("rng", ["0..1", "-4..-1", "-1..1"])
def test_log_spacing_needs_positive_ends(cmd, rng, capsys):
    r = Repl()
    r.s.define("a = 1\nfit = @[w: R] (w - a)^2")
    line = f"{cmd} fit a={rng} (3 log)"
    if cmd == ":follow":
        with pytest.raises(ValueError, match="positive"):
            r.command(line)
    r.feed(line)
    assert "log spacing needs positive endpoints" in capsys.readouterr().out
    assert r.s.blocks[("def", "a")] == "a = 1" and not r.s._witnesses


def test_refine_says_what_to_pass_when_nothing_is_a_function():
    s = Session()
    s.define("fit = @[w: R] (w - 1)^2")
    with pytest.raises(ValueError, match=r"s\.refine\('fit', N="):
        s.refine("fit")


@pytest.mark.parametrize("via", ["", "fit via newton", "fit via lbfgs(200) >> newton quad 64"])
def test_refine_grows_the_basis_sel_chose_by_itself(via):
    s = Session()
    s.define("fit = @[u: R -> R] int[x: 0..1] (u(x) - exp(x))^2")
    if via:
        s.define(via)
    r = s.refine("fit")
    assert r.ladders["u"] == [24, 38]
    assert [w.values["u"].coefficients.shape for w in r.witnesses] == [(24,), (38,)]
    assert r.ladders["quad"][-1] >= 2 * 38 + 6
    assert r.resolved


def test_refine_reads_one_size_as_every_axis():
    s = Session()
    s.define("fit = @[u: (R, R) -> R] int[x: 0..1, y: 0..1] (u(x, y) - x y)^2\n"
             "fit via newton disc u: cheb(6)")
    r = s.refine("fit")
    assert [w.values["u"].coefficients.shape for w in r.witnesses] == [(6, 6), (10, 10)]


@pytest.mark.parametrize("names, disc", [("x", "8"), ("x, y", "6, 5"), ("x, y", "6"),
                                         ("x, y, z", "5, 4, 6")])
def test_a_function_start_is_projected_in_any_dimension(names, disc):
    from numpy.polynomial import chebyshev as Ch
    vs = names.split(", ")
    s = Session()
    doms = ", ".join(f"{v}: 0..{i + 1}" for i, v in enumerate(vs))
    want = " + ".join(f"{i + 2} {v}^2" for i, v in enumerate(vs)) + (" + x z" if "z" in vs else "")
    s.define(f"fit = @[u: ({', '.join('R' for _ in vs)}) -> R] int[{doms}] (u({names}) - 1)^2"
             if len(vs) > 1 else f"fit = @[u: R -> R] int[{doms}] (u(x) - 1)^2")
    s.define(f"fit via newton disc u: cheb({disc})")
    c = s.set_start("u", want)
    at = [0.3, 1.1, 2.2][:len(vs)]
    t = [2 * p / (i + 1) - 1 for i, p in enumerate(at)]
    for ti in t:
        c = Ch.chebval(ti, c)
    exact = sum((i + 2) * p ** 2 for i, p in enumerate(at)) + (at[0] * at[2] if len(at) > 2 else 0)
    assert float(c) == pytest.approx(exact, abs=1e-9)
    assert s.run("fit").converged


def _follow(ys, verdicts):
    from sellab._session import FollowResult
    r = FollowResult("fit", "a")
    r.values = [float(i) for i in range(len(ys))]
    r.objectives, r.converged = list(ys), list(verdicts)
    r.witnesses = [None] * len(ys)
    return Repl()._follow_fig(r)


def _stars(fig):
    return [tuple(float(v[0]) for v in ln.get_data()) for ln in fig.axes[0].lines
            if ln.get_marker() == "*"]


def test_the_star_never_lands_on_a_solve_that_did_not_converge():
    assert _stars(_follow([5, 3, 1, 4, 6], [True] * 5)) == [(2.0, 1.0)]
    # the stalled point is lower, and is not the minimum
    assert _stars(_follow([5, 3, 1, 4, 6], [True, True, False, True, True])) == [(1.0, 3.0)]
    # without it the curve only falls: nothing brackets a minimum
    assert _stars(_follow([5, 4, 1, 3, 2], [True, True, False, True, True])) == []
    assert _stars(_follow([5, 3, 1], [False] * 3)) == []
    assert _stars(_follow([5, np.nan, 1, 4], [True] * 4)) == [(2.0, 1.0)]


def test_new_starts_clean():
    r = Repl()
    for line in ["a = 2", "fit = @[w: R] (w - a)^2", "", "fit", ":cmap gray", ":wl 1 2",
                 ":hold on", ":plot a x ; x=0..1", ":panel old", ":add curve a x ; x=0..1",
                 ":warm on", ":data k=3", "-- xaxis: metres"]:
        r.feed(line)
    r.feed(":new")
    fresh = Repl()
    for name, v in vars(fresh).items():
        if name != "s":
            assert getattr(r, name) == v, name
    old, new = vars(r.s).copy(), vars(Session()).copy()
    assert old.pop("_weights").snapshot() == new.pop("_weights").snapshot()
    assert old == new
    r.feed(":panel new")
    r.feed(":add curve x ; x=0..1")
    r.feed(":figure")
    assert [ax.get_title() for ax in r.last_fig.axes] == ["new"]


NET = """scale = 1.0
xs[r: 0..31] = r / 16 - 1
ys[r: 0..31] = xs[r]^2
lin(n, m) ? W[m, n], b[m] = \\x. W x + b
act(d) ? U[d, d] = \\x. tanh(U x)
net = lin(1, 4) >> act(4) >> lin(4, 1)
fit = @ +[r: 0..31] scale sum((net([xs[r]]) - ys[r])^2)
fit via lbfgs(50)"""


def _refused_follow(s, tmp_path):
    s.follow("fit", "scale", [2.0, 3.0], ref="[scale, scale]")


def _refused_follow_that_moves_nothing(s, tmp_path):
    # the first value is the one the session has, so no program is rebuilt,
    # and the reference solves `again`, which fits the same network
    s.follow("fit", "scale", [1.0, 3.0], ref="[again, again]")


def _refused_load(s, tmp_path):
    path = tmp_path / "bad.sel"
    path.write_text("scale = 7.0\nc = (1 +\n")
    s.load(path)


def _refused_define(s, tmp_path):
    s.define("scale = 7.0\nc = (1 +")


@pytest.mark.parametrize("refused", [_refused_follow, _refused_follow_that_moves_nothing,
                                     _refused_load, _refused_define])
def test_a_refused_change_leaves_a_fitted_network_as_it_was(refused, tmp_path):
    s = Session()
    s.define(NET)
    s.define("again = @ +[r: 0..31] sum((net([xs[r]]) - 3)^2)\n"
             "again via lbfgs(5)")
    w = s.run("fit")
    before = np.asarray(s.eval("net([0.5])"))
    with pytest.raises(Exception):
        refused(s, tmp_path)
    assert np.array_equal(np.asarray(s.eval("net([0.5])")), before)
    assert s._witnesses == {"fit": w}
    # and it still stands after the next change that is accepted
    s.define("other = 3")
    assert np.array_equal(np.asarray(s.eval("net([0.5])")), before)


def test_a_name_defined_later_is_accepted_by_try_define_too():
    s = Session()
    s.try_define("b = a + 1")
    s.try_define("a = 1")
    assert float(s.eval("b")) == 2.0


@pytest.mark.parametrize("cmd", [":follow", ":add follow"])
@pytest.mark.parametrize("rng", ["1..2 (0)", "1..2 (0 log)"])
def test_a_sweep_over_no_values_is_refused(cmd, rng, capsys):
    r = Repl()
    r.s.define("a = 1\nfit = @[w: R] (w - a)^2")
    r.feed(f"{cmd} fit a = {rng}")
    assert "a sweep needs at least one value" in capsys.readouterr().out
    assert r.s.blocks[("def", "a")] == "a = 1" and not r.s._witnesses


def test_a_sweep_over_an_empty_list_is_refused(capsys):
    r = Repl()
    r.s.define("a = 1\nfit = @[w: R] (w - a)^2")
    r.feed(":follow fit a = []")
    assert "a sweep needs at least one value" in capsys.readouterr().out


LINE = "lin(n, m) ? W[m, n], b[m] = \\x. W x + b\nnet = lin(1, 1)"
LINEFIT = "easy = @ sum((net([1.0]) - [t])^2) + sum((net([2.0]) - [3.0])^2)\neasy via lbfgs(200)"


def _line():
    s = Session()
    for block in LINE.split("\n") + ["t = 2.0"] + [LINEFIT.split("\n")[0], LINEFIT.split("\n")[1]]:
        s.define(block)
    s.run("easy")
    return s


def _at3(s):
    return float(np.asarray(s.eval("net([3.0])[0]")))


@pytest.mark.parametrize("name", ["b", "W", "x", "n", "bq"])
def test_a_global_named_like_a_part_of_a_layer_leaves_its_fit_alone(name):
    s = _line()
    w = s._witnesses["easy"]
    s.define(f"{name} = 7.0")
    assert _at3(s) == pytest.approx(4, abs=1e-4)
    assert s._witnesses["easy"] is w and s.sources({"net"}) == [w]


def test_a_network_whose_fit_a_change_let_go_is_fitted_again():
    for read in (_at3, lambda s: float(s.sample("net([x])[0]", x=np.array([3.0]))[0])):
        s = _line()
        s.define("t = 3.0")                      # now flat: 3 at 1 and at 2
        assert read(s) == pytest.approx(3, abs=1e-4)
        assert [w.label for w in s.sources({"net"})] == ["easy"]
    s = _line()                                  # a solve that holds net still
    s.define("far = @[z: R] (z - net([3.0])[0])^2")
    s.define("t = 3.0")
    assert float(s.run("far").values["z"]) == pytest.approx(3, abs=1e-4)
