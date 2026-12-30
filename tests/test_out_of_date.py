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
