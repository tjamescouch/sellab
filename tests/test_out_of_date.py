"""A change lets go every answer that rests on it, however far down, and no
reader hands out a network's old or untrained weights for what they were. Only
straight lines through two points are fitted here."""
import numpy as np
import pytest

from sellab._export import export_walk
from sellab._repl import Repl
from sellab._session import Session
from sellab._weights import OutOfDate

LINE = """lin(n, m) ? W[m, n], b[m] = \\x. W x + b
net = lin(1, 1)
t = 2.0
easy = @ sum((net([1.0]) - [t])^2) + sum((net([2.0]) - [3.0])^2)
easy via lbfgs(200)"""
TOP = """net2 = lin(1, 1)
top = @[net2] sum((net2(net([1.0])) - [2.0])^2) + sum((net2(net([2.0])) - [3.0])^2)
top via lbfgs(300)"""
AT3 = "net([3.0])[0]"
TOP3 = "net2(net([3.0]))[0]"


def fit(target, name="more", net="net"):
    """A line through (1, target) and (2, target)."""
    return (f"{name} = @ sum(({net}([1.0]) - [{target}])^2) + sum(({net}([2.0]) - [{target}])^2)\n"
            f"{name} via lbfgs(200)")


def session(*blocks, cls=Session):
    s = cls()
    for b in blocks:
        s.define(b)
    return s


def at(s, expr=AT3):
    return float(np.asarray(s.eval(expr)))


def near(value):
    return pytest.approx(value, abs=1e-3)


def prompt(*lines):
    r = Repl()
    r.said = []
    r.say = lambda *a: r.said.append(" ".join(map(str, a)))
    for ln in lines:
        r.feed(ln)
        r.flush()
    return r


def feed(r, line):
    """What the prompt says to one line."""
    del r.said[:]
    r.feed(line)
    r.flush()
    return "\n".join(r.said)


def drawn(fig):
    """Every number in a figure, but not the words."""
    out = []
    for ax in fig.axes:
        out += [np.asarray(ln.get_ydata(), float).ravel() for ln in ax.lines]
        out += [np.asarray(im.get_array(), float).ravel() for im in [*ax.images, *ax.collections]
                if im.get_array() is not None]
        out += [np.array([p.get_height() for p in ax.patches if hasattr(p, "get_height")], float)]
    return np.concatenate(out)


READERS = {
    "value": [AT3],
    "through a function": ["h(3.0)"],
    "through two definitions": ["k2"],
    "a fit upstream": [TOP3],
    "plot": [":plot net([x])[0] ; x=0..3"],
    "plot of a function": [":plot h(x) ; x=0..3"],
    "plot of two variables": [":plot net([x + y])[0] ; x=0..1, y=0..1"],
    "plot of an array": [":plot [net([1.0])[0], k2, 1.0]"],
    "plot held": [":hold on", ":plot net([x])[0] ; x=0..3"],
    "add curve": [":panel p", ":add curve net([x])[0] ; x=0..3", ":figure"],
    "add image": [":panel p", ":add image net([x + y])[0] ; x=0..1, y=0..1", ":figure"],
    "contour": [":contour net2(net([x + y]))[0] ; x=0..1, y=0..1"],
    "contour with arrows": [":contour x + y ; x=0..1, y=0..1 arrows [h(x), h(y)]"],
    "compare": [":compare [k2, h(1.0)] ; [1.0, 2.0]"],
    "compare weights": [":compare easy.lin0.W ; [[1.0]]"],
    "data": [":data q=easy.lin0.W", "q[0, 0]"],
    "hist": [":hist [k2, h(1.0), h(2.0)]"],
    "spectrum": [":spectrum easy.lin0.W"],
    "landscape": [":landscape easy"],
    "landscape of the last": [":landscape"],
    "plot of the last": [":plot"],
    "follow": [":follow far c=1..2 (2)"],
    "follow, plotted": [":follow far c=1..2 (2) plot h(c) + z"],
    "start": [":start z = h(3.0)", "far"],
    "solve": ["far"],
}
DEFS = ["h(x) = net([x])[0]", "k = net([3.0])[0]", "k2 = k + 1", "c = 1.0",
        "far = @[z: R] (z - c h(3.0))^2"]


@pytest.mark.parametrize("change", ["define", "data", "load"])
@pytest.mark.parametrize("reader", READERS)
def test_every_reader_answers_as_a_fresh_session_does(reader, change, tmp_path):
    """After the data changes, each reader gives what a session started with
    the new data gives, or an error in both; and nothing is left untrained."""
    path = tmp_path / "t.sel"
    path.write_text("t = 1.0\n")
    then = {"define": "t = 1.0", "data": ":data t=1.0", "load": f":load {path}"}[change]
    line = LINE if change != "data" else LINE.replace("t = 2.0\n", "")
    first = [":data t=2.0"] if change == "data" else []
    runs = ["easy", "top", "easy"]
    old = prompt(*first, line, TOP, *DEFS, *runs, "k2", then)
    new = prompt(*first, line, TOP, *DEFS, then, *runs)
    old.last_fig = new.last_fig = None
    for ln in READERS[reader]:
        a, b = feed(old, ln), feed(new, ln)
    assert old.last_error is None and "cannot" not in a + b, (a, b)
    assert (old.last_fig is None) == (new.last_fig is None)
    if ln.startswith(":"):
        assert drawn(old.last_fig) == pytest.approx(drawn(new.last_fig), abs=2e-3)
    else:
        assert np.asarray(old.s.eval("k2")) == near(6.0)
        for x, y in zip(a.split(), b.split()):
            try:
                assert float(x) == near(float(y))
            except ValueError:
                pass


def test_a_plot_after_the_data_changed_draws_the_new_fit():
    r = prompt(LINE, "easy", "t = 1.0", ":plot net([x])[0] ; x=0..3")
    assert r.last_fig.axes[0].lines[0].get_ydata()[-1] == near(5)
    assert "easy" in r.last_fig.axes[0].get_title()


def test_a_solve_that_failed_is_not_forgotten():
    r = prompt(LINE, "easy", "t = nowhere")
    for _ in range(3):
        assert "nowhere" in feed(r, AT3)
        assert "nowhere" in feed(r, ":plot net([x])[0] ; x=0..3") and r.last_fig is not None
    feed(r, "t = 3.0")
    assert float(feed(r, AT3)) == near(3)


def test_a_solve_that_was_interrupted_is_not_forgotten(monkeypatch):
    import sel
    s = session(LINE)
    s.run("easy")
    s.define("t = 1.0")
    run = sel.Program.run

    def stopped(self, *a, **kw):
        run(self, *a, **kw)                  # as late as it can be: it has stored them
        raise KeyboardInterrupt
    monkeypatch.setattr(sel.Program, "run", stopped)
    for _ in range(2):
        with pytest.raises(KeyboardInterrupt):
            at(s)
    # nor may a reader that asks the program itself have them
    with pytest.raises(OutOfDate, match="net was fitted by easy, .* run easy again"):
        s.program.eval(AT3)
    monkeypatch.undo()
    assert at(s) == near(5)


def test_a_warm_solve_that_was_interrupted_leaves_the_answer_it_had(monkeypatch):
    import sel
    s = session(LINE)
    w = s.run("easy")
    run = sel.Program.run

    def stopped(self, *a, **kw):
        run(self, *a, **kw)
        raise KeyboardInterrupt
    s.define(fit(7.0))
    monkeypatch.setattr(sel.Program, "run", stopped)
    with pytest.raises(KeyboardInterrupt):
        s.run("more")
    assert at(s) == near(4) and s.sources({"net"}) == [w]


def test_a_fit_on_a_fitted_network_goes_with_it():
    r = prompt(LINE, TOP, "easy", "top", "t = 1.0")
    assert not r.s._witnesses
    assert float(feed(r, TOP3)) == near(4)
    assert set(r.s._witnesses) == {"easy", "top"}


def test_fits_that_share_a_layer_go_together():
    s = session(LINE.split("\nnet")[0], "l1 = lin(1, 1)", "a2 = lin(1, 1)", "b2 = lin(1, 1)",
                "A = l1 >> a2", "B = l1 >> b2", "t = 2.0",
                "fa = @ sum((A([1.0]) - [t])^2) + sum((A([2.0]) - [3.0])^2)\nfa via lbfgs(300)",
                "fb = @[b2] sum((B([1.0]) - [2.0])^2) + sum((B([2.0]) - [3.0])^2)\nfb via lbfgs(300)")
    s.run("fa")
    s.run("fb")
    s.define("t = 1.0")
    assert not s._witnesses                     # fb does not name t, and rests on l1
    assert at(s, "B([3.0])[0]") == near(4)
    assert at(s, "A([3.0])[0]") == near(5)


def test_a_fit_lapses_when_another_takes_the_network_it_rests_on():
    s = session(LINE, TOP, fit(7.0), "far = @[z: R] (z - net([3.0])[0])^2")
    s.run("far")                                # on a network nobody has trained
    s.run("easy")
    assert "far" not in s._witnesses
    assert float(s.run("far").values["z"]) == near(4)
    s.run("top")
    s.run("more")
    assert set(s._witnesses) == {"easy", "more"} and at(s) == near(7)
    # the one named last has it, and an earlier answer comes back whole
    s.run("easy")
    assert at(s) == near(4) and [w.label for w in s.sources({"net"})] == ["easy"]
    s.define("other = 1.0")
    assert at(s) == near(4)


def test_two_networks_fitted_on_each_other_keep_their_turns():
    s = session(LINE.split("\nnet")[0], "a = lin(1, 1)", "b = lin(1, 1)", "t = 2.0",
                "fa = @[a] sum((a([1.0]) - [t])^2) + sum((a([2.0]) - [3.0] - 0.01 b([1.0]))^2)",
                "fa via lbfgs(200)",
                "fb = @[b] sum((b([1.0]) - a([1.0]))^2) + sum((b([2.0]) - [3.0])^2)",
                "fb via lbfgs(200)")
    s.run("fa")
    s.run("fb")
    assert set(s._witnesses) == {"fa", "fb"}
    s.define("t = 1.0")
    assert not s._witnesses
    assert at(s, "b([1.0])[0]") == near(1)
    assert set(s._witnesses) == {"fa", "fb"}
    assert any("rest on each other" in n and "untrained" in n for n in s.notes)


def test_a_definition_of_a_definition_follows_the_weights():
    s = session(LINE, fit(7.0), "k = net([3.0])[0]", "k2 = k + 1")
    at(s, "k2")
    s.run("easy")
    assert at(s, "k2") == near(5)
    s.run("more")
    assert at(s, "k2") == near(8)


def test_a_layer_that_reads_a_changed_global_takes_its_fit_with_it():
    s = session("g = 1.0", LINE.replace("W x + b", "g W x + b"))
    w = s.run("easy")
    s.define("b = 7.0")                         # the layer's own name: nothing changes
    assert s._witnesses["easy"] is w
    s.define("g = 0.0")                         # now flat: the mean of 2 and 3
    assert "easy" not in s._witnesses
    assert at(s) == near(2.5)


def test_a_network_whose_fit_is_gone_for_good_is_refused():
    s = session(LINE)
    s.run("easy")
    s.define("easy = 3.0")
    for _ in range(2):
        with pytest.raises(OutOfDate, match="easy, which is no longer a selection"):
            at(s)
    s.define(fit(7.0))
    s.run("more")
    assert at(s) == near(7)


def test_a_solve_redefined_to_leave_the_network_alone_says_it_is_untrained():
    s = session(LINE)
    s.run("easy")
    s.define("easy = @[z: R] (z - 1)^2")
    fresh = session(LINE)
    assert at(s) == near(at(fresh))
    assert s.notes == ["easy no longer trains net, which is untrained"]


def test_another_network_of_the_name_is_not_read_untrained():
    s = session(LINE)
    s.run("easy")
    s.define("net = lin(1, 1) >> lin(1, 1)")
    with pytest.raises(OutOfDate):
        s.program.eval(AT3)
    assert at(s) == near(4)


def test_tensors_of_a_solve_let_go_say_so(tmp_path):
    r = prompt(LINE, TOP, "easy", "top", "t = 1.0")
    assert "easy.lin0.W" in feed(r, ":artifacts")
    for ln in r.said:
        assert ("out of date" in ln) == ("[solve " in ln), ln
    r.feed(":step easy.lin0.W")
    assert any(ln.startswith("!! out of date") for ln in r.said)
    made = {e["key"]: e for e in export_walk(r, tmp_path)["entries"]}
    assert "out of date" in made["easy.lin0.W"]["origin"]
    # one that cannot be solved again is not bound
    r.feed("t = nowhere")
    r.flush()
    feed(r, ":data q=easy.lin0.W")
    assert "q" not in r.s.data


def test_the_served_page_is_told_what_is_out_of_date():
    r = prompt(LINE, "easy")
    feed(r, ":serve")
    try:
        feed(r, AT3)
        assert "out of date" not in r.live.seen[AT3].origin
        feed(r, "t = 1.0")
        assert "out of date" in r.live.seen[AT3].origin
        assert "out of date" in r.live.seen["easy.lin0.W"].origin
        feed(r, AT3)
        assert "out of date" not in r.live.seen[AT3].origin
        assert float(r.live.seen[AT3].value) == near(5)
    finally:
        feed(r, ":serve off")


def test_what_solves_in_a_program_of_its_own_refuses_a_fitted_network():
    s = session(LINE, "u = @[f: R -> R] int[x: 0..1] (f(x) - net([x])[0])^2",
                "u via newton disc f: cheb(4) quad 8", "h(x) = net([x])[0]")
    s.run("easy")
    with pytest.raises(ValueError, match="reads a network it does not train"):
        s.refine("u")
    with pytest.raises(ValueError, match="weights of a network"):
        s.fixed("h(q)", "Q8.8")


FITTED = "easy = @[{}] +[i: 0..k-1] (pred(1.0 i) - 2 i)^2\neasy via lbfgs(200)"


@pytest.mark.parametrize("defs, trained", [
    ("", "net"),
    ("n2 = net", "n2"),                                    # by another name
    ("n2 = net\nn3 = n2", "n3"),
    ("l1 = lin(1, 1)\nl2 = lin(1, 1)\nnet = l1 >> l2", "net"),
    ("l1 = lin(1, 1)\nl2 = lin(1, 1)\nnet = l1 >> l2", "l1, l2"),
])
def test_a_fit_that_trains_its_network_through_a_helper_can_be_refined(defs, trained):
    s = session(LINE.split("\nnet")[0], *([] if "net =" in defs else ["net = lin(1, 1)"]),
                *defs.split("\n") if defs else [], "k = 4", "pred(x) = net([x])[0]", FITTED.format(trained))
    r = s.refine("easy", k=[4, 5])
    assert "resolved" in str(r)
    assert at(s, "pred(3.0)") == near(6)


@pytest.mark.parametrize("trained", ["l1", "l2"])
def test_a_fit_of_one_layer_of_two_cannot_be_refined(trained):
    s = session(LINE.split("\nnet")[0], "l1 = lin(1, 1)", "l2 = lin(1, 1)", "net = l1 >> l2", "k = 4",
                "pred(x) = net([x])[0]", FITTED.format(trained))
    with pytest.raises(ValueError, match="reads a network it does not train"):
        s.refine("easy", k=[4, 5])


def test_a_solve_that_reads_a_network_through_a_helper_cannot_be_refined():
    s = session(LINE, "h(x) = net([x])[0]", "far = @[z: R] (z - k h(3.0))^2", "k = 1.0")
    with pytest.raises(ValueError, match="reads a network it does not train"):
        s.refine("far", k=[1, 2])


# Two lines, each fitted through the other: a1 wants net(2) = 3 and net2(net(1))
# = t, b1 wants net2(net(1)) = t and net2(net(2)) = 4.
MUTUAL = [LINE.split("\nt =")[0], "net2 = lin(1, 1)", "t = 2.0",
          "a1 = @[net] sum((net2(net([1.0])) - [t])^2) + sum((net([2.0]) - [3.0])^2)\na1 via lbfgs(300)",
          "b1 = @[net2] sum((net2(net([1.0])) - [t])^2) + sum((net2(net([2.0])) - [4.0])^2)\nb1 via lbfgs(300)"]
BOTH = "net2(net([2.0]))[0]"
MOVED = "b1 and a1 rest on each other, and a1 has refitted net since b1 was solved"


def moved():
    """The prompt after a change that both fits have to follow: b1 is solved
    first, and then a1 moves the network that b1 was solved from."""
    r = prompt(*MUTUAL, "a1", "b1", "t = 1.0")
    said = feed(r, BOTH)
    assert abs(float(said.split("\n")[0]) - 4) > 1, said       # not what b1 asks for
    assert MOVED in said
    return r


def test_a_value_says_when_a_network_has_moved_under_the_fit_it_reads():
    r = moved()
    for _ in range(2):                                         # each time it is read
        assert MOVED in feed(r, BOTH)
    assert MOVED in feed(r, "net2([1.0])[0]")
    assert "rest on each other" not in feed(r, "net([2.0])[0]")    # a1 is the newer, and is met
    assert "rest on each other" not in feed(r, "t + 1")


def test_every_other_reader_says_so_too(tmp_path):
    r = moved()
    word = "a1 has refitted net since"
    key = next(k for k in r.s.artifacts if k.startswith("b1.") and k.endswith(".W")
               and r.s.artifacts[k].stale is None)
    assert MOVED in feed(r, f":data K = {key}")
    assert word in r.s.artifacts["data.K"].origin and word in r.s.artifacts[key].origin
    assert word in feed(r, f":compare [{BOTH}, 1.0] ; [4.0, 1.0]")
    for line in (f":plot net2(net([x]))[0] ; x=0..2", ":plot b1", f":hist [{BOTH}, 1.0, 2.0]"):
        r.last_fig = None
        feed(r, line)
        fig = r.last_fig
        text = " ".join([t.get_text() for t in fig.texts]
                        + [ax.get_title() + ax.get_title(loc="left") for ax in fig.axes])
        assert word in " ".join(text.split()), line            # the title is wrapped
    r.feed("far = @[z: R] (z - net2([1.0])[0])^2")
    assert f"converged, but reads b1 (converged, but {word})" in feed(r, "far")
    assert word in r._read_from(BOTH)                          # what :serve sends with a value


def test_a_fit_named_again_is_solved_again_from_the_network_that_moved():
    r = moved()
    assert "converged" in feed(r, "b1") and at(r.s, BOTH) == near(4)
    said = feed(r, BOTH)                                       # now a1 is the older
    assert "a1 and b1 rest on each other, and b1 has refitted net2" in said and MOVED not in said
    assert set(r.s._witnesses) == {"a1", "b1"}                 # and nothing solved by itself
    for _ in range(4):
        feed(r, "a1")
        feed(r, "b1")
    # each is solved from the other as it stands: there is nothing more to say
    assert "rest on each other" not in feed(r, BOTH)
    assert at(r.s, BOTH) == near(4) and at(r.s, "net([2.0])[0]") == near(3)


def test_reading_and_drawing_solve_no_mutual_fit_again():
    r = moved()
    held = dict(r.s._witnesses)
    for line in (BOTH, ":plot b1", ":plot a1", BOTH, f":plot net2(net([x]))[0] ; x=0..2"):
        feed(r, line)
    assert r.s._witnesses == held


def test_fits_that_do_not_rest_on_each_other_say_nothing():
    r = prompt(LINE, TOP, "easy", "top", "t = 1.0")
    assert "rest on each other" not in feed(r, TOP3)
    r.feed(fit(7.0))
    for line in ("more", "top", TOP3, "easy", TOP3):
        assert "rest on each other" not in feed(r, line), line


def test_an_undone_edit_takes_back_what_was_said_of_a_fit():
    r = moved()
    before = {n: list(w.moved) for n, w in r.s._witnesses.items()}
    assert before == {"a1": [], "b1": [("net", "a1")]}
    with pytest.raises(RuntimeError):
        with r.s._all_or_nothing():
            a1 = r.s._witnesses["a1"]
            r.s.run("b1", start={})
            assert a1.moved == [("net2", "b1")]
            raise RuntimeError
    assert {n: list(w.moved) for n, w in r.s._witnesses.items()} == before


# ---------------------------------------------- which fit stands, whatever the order

NETS = LINE.split("\n")[0] + "\nnet = lin(1, 1)\nnet2 = lin(1, 1)\nnet3 = lin(1, 1)\nt = 2.0\nu = 4.0"


def line(name, net, first, v1, v2):
    """A line through two made-up points, which one newton step solves."""
    return (f"{name} = @[{net}] sum(({first} - [{v1}])^2) + sum(({net}([2.0]) - [{v2}])^2)\n"
            f"{name} via newton")


@pytest.fixture
def solves(monkeypatch):
    import sel
    ran, run = [], sel.Program.run
    monkeypatch.setattr(sel.Program, "run", lambda p, n, *a, **k: ran.append(n) or run(p, n, *a, **k))
    return ran


def answered(r, text):
    """What the prompt says, which is never an error or a refusal."""
    said = feed(r, text)
    assert not [w for w in ("error", "out of date", "cannot") if w in said], (text, said)
    return said


PRE = line("pre", "net", "net([1.0])", "u", "3.0")
TURNS = [line("a1", "net", "net2(net([1.0]))", "t", "3.0"), line("b1", "net2", "net2(net([1.0]))", "t", "5.0")]


@pytest.mark.parametrize("order", [["a1", "b1", "pre", "pre"], ["pre", "a1", "b1", "pre", "a1", "pre"],
                                   ["a1", "pre", "a1", "pre"], ["b1", "a1", "b1", "pre", "b1", "pre"]])
def test_an_earlier_fit_named_again_comes_back_whole(order):
    r = prompt(NETS, PRE, *TURNS)
    for name in order:
        assert "converged" in answered(r, name)
        fit = r.s._weights.standing[name]                      # all of it, and in force
        assert all(r.s._weights.made[k] is fit for k in fit.trained), (order, name)
        assert all(f is None or f.label in r.s._weights.standing for f in fit.rests.values())
    assert at(r.s, "net([1.0])[0]") == near(4) and at(r.s, "net([2.0])[0]") == near(3)


def test_an_earlier_fit_is_solved_again_when_what_it_read_would_go_with_it(solves):
    fits = [line("base", "net2", "net2([1.0])", "u", "5.1"), line("f", "net", "net2(net([1.0]))", "t", "3.0"),
            line("x", "net3", "net(net3([1.0]))", "t", "1.0"), line("g", "net", "net3(net([1.0]))", "u", "3.0"),
            line("h", "net2", "net(net2([1.0]))", "t", "5.1")]
    s = session(NETS, *fits)
    for name in ("base", "f", "x", "g", "h"):
        s.run(name)
    # f was solved from net2 as base left it. h has it now, from g's net, which
    # f would put its own in place of: so h goes, and f with it
    solves.clear()
    s.run("f")
    w = s._weights
    assert solves[-1] == "f" and len(solves) <= len(fits), solves
    assert all(w.stands(w.made[k]) for f in w.standing.values() for k in f.rests if k in w.made)
    assert at(s, "net2(net([1.0]))[0]") == near(2) and at(s, "net([2.0])[0]") == near(3)


def test_a_fit_kept_for_a_newer_one_still_says_that_its_network_was_refitted(solves):
    s = session(NETS, line("a2", "net2", "net2([1.0])", "t", "3.1"), line("a1", "net", "net(net2([1.0]))", "u", "5.2"),
                line("b3", "net3", "net(net3([1.0]))", "u", "3.1"), line("b2", "net2", "net(net2([1.0]))", "t", "5.2"),
                line("b1", "net", "net3(net([1.0]))", "t", "3.1"))
    for name in ("a2", "a1", "b3", "b2", "b1"):
        s.run(name)
    # b1 was solved from b3 and so from a1, which stays; b2 goes with a1's net
    assert "b2" not in s._witnesses and s._witnesses["a1"].moved == [("net2", "b2")]
    solves.clear()
    s.run("a1")
    assert solves[-1] == "a1" and not s._witnesses["a1"].moved, solves
    assert at(s, "net(net2([1.0]))[0]") == near(4)


@pytest.mark.parametrize("turn", [["ub", "ta"], ["ta", "ub"]])
def test_the_fit_named_last_still_has_the_network_after_a_change(turn):
    ub, ta = line("ub", "net", "net([1.0])", "u", "5.2"), line("ta", "net", "net([1.0])", "t", "3.1")
    r = prompt(NETS, *[{"ub": ub, "ta": ta}[n] for n in turn], line("on", "net2", "net(net2([1.0]))", "t", "5.2"))
    for last, want in (("ub", 4.6), ("ta", 1.4), ("ub", 4.6)):
        for text in (last, "on", "u = 7.9", "t = 3.7", "on", "u = 4.6", "t = 1.4", "on"):
            answered(r, text)
        assert at(r.s, "net([1.0])[0]") == near(want), last
        assert at(r.s, "net(net2([1.0]))[0]") == near(1.4), last


RING = [line("fl", "net", "net2(net([1.0]))", "t", "3.0"), line("fm", "net2", "net3(net2([1.0]))", "u", "5.0"),
        line("fn", "net3", "net(net3([1.0]))", "t", "1.0")]
GA = line("ga", "net", "net([1.0])", "u", "3.0")


@pytest.mark.parametrize("more", [[], [GA]])
def test_three_networks_fitted_in_a_ring_come_to_an_answer(more, solves):
    r = prompt(NETS, *RING, *more)
    for text in ("fl", "fm", "fn", "t = 1.0", "net3([1.0])[0]", "net(net3([1.0]))[0]", "fn", "net(net3([1.0]))[0]"):
        solves.clear()
        said = answered(r, text)
        assert len(solves) <= len(RING + more), (text, solves)  # each at most once
    assert float(said.split("\n")[0]) == pytest.approx(1, abs=1e-3)    # what fn asks for


@pytest.mark.parametrize("seed", range(24))
def test_no_order_of_naming_editing_and_reading_leaves_a_fit_on_nothing(seed, solves):
    import random
    rng = random.Random(seed)                               # no two rows ask for the same thing
    nets = ["net", "net2", "net3"][:rng.choice([2, 3])]
    fits, at_ = {}, {"t": 2.3, "u": 4.6}
    for i, n in enumerate(nets):
        for j in range(rng.choice([1, 2])):
            m, v2 = rng.choice(nets), rng.choice(["3.1", "5.2"])
            first = f"{n}([1.0])" if m == n else rng.choice([f"{m}({n}([1.0]))", f"{n}({m}([1.0]))"])
            fits[f"f{i}{j}"] = (n, first, rng.choice("tu"), v2)
    order = rng.sample(list(fits), len(fits))
    r = prompt(NETS, "t = 2.3", "u = 4.6", *(line(f, *fits[f]) for f in order))
    done = []
    for _ in range(8):
        kind = rng.random()
        if kind < 0.5:
            text = rng.choice(order)
        elif kind < 0.75:
            v = rng.choice("tu")
            at_[v] = rng.choice([1.4, 2.3, 3.7] if v == "t" else [4.6, 6.7, 7.9])
            text = f"{v} = {at_[v]}"
        else:
            text = f"{rng.choice(nets)}({rng.choice(nets)}([2.0]))[0]"
        done.append(text)
        solves.clear()
        answered(r, text)
        assert len(solves) <= len(fits), (done, solves)
        w = r.s._weights                                       # no fit outlives what holds a network it read
        assert all(w.made.get(k) is None or w.stands(w.made[k]) or f.witness.moved
                   for f in w.standing.values() for k in f.rests), done
        for n in nets:                                         # what is due is solved by its reader
            answered(r, f"{n}([1.0])[0]")
        for name, fit in w.standing.items():
            if fit.witness.moved or any(w.made.get(k) is not fit for k in fit.trained):
                continue                                       # said, or not the one in force
            net, first, v1, v2 = fits[name]
            for e, v in ((first, v1), (f"{net}([2.0])", v2)):
                assert at(r.s, e + "[0]") == pytest.approx(float(at_.get(v, v)), abs=1e-2), (done, name)
