"""Which solve made each weight of the session's networks.

sel keeps a network's weights in the store of one Program. The session
rebuilds its Program on every change, and what it finds in a new store are the
weights the network was made with. So the record is kept here, and every
program of a session reads a weight through `Weights.read`: it gives the weight
its last solve left, or refuses when a change has put that solve out of date.
Nothing else in the package may hand out a weight.
"""
from __future__ import annotations

import weakref


class OutOfDate(ValueError):
    """What was asked for rests on a solve that a change has let go."""


class Fit:
    """One finished solve: the weights it left, and for each weight it read and
    did not train, the fit that had made it (None: nobody yet)."""

    def __init__(self, label: str, witness, trained: dict, rests: dict):
        self.label, self.witness = label, witness
        self.trained, self.rests = trained, rests


class Weights:
    """A weight keeps one key for life; a rebuilt program's slots are given the
    keys of the ones they replace."""

    def __init__(self, session):
        self.session = session
        self.keys: dict[int, int] = {}               # slot id -> key, any program
        self.made: dict[int, Fit] = {}               # key -> the fit that made it
        self.standing: dict[str, Fit] = {}           # label -> its fit, if in force
        self.holds: dict[str, list] = {}             # definition -> [(key, shape)]
        self.pending = False                         # one of them could not be built
        self._programs = weakref.WeakSet()
        self._log: dict | None = None                # weights read by the solve in hand
        self._free = lambda key: False               # out of date, but it may read them

    def snapshot(self):
        return {t: getattr(self, t).copy() for t in ("made", "standing", "holds")}

    def restore(self, held):
        vars(self).update(held)
        self.mark()

    # -------------------------------------------------------------- the gate
    def read(self, store, slot):
        """What `store.get` answers in every program of the session."""
        if slot.owner is None:                       # a selection's own unknown
            return store.values.get(slot.id)
        key = self.keys.get(slot.id, slot.id)
        if self._log is not None:
            self._log[key] = slot
        fit = self.made.get(key)
        if fit is None:
            return store.values.get(slot.id)
        if self.stands(fit):
            return fit.trained[key]
        if self._free(key):
            return store.values.get(slot.id)
        raise OutOfDate(self.refusal(key))

    def stands(self, fit) -> bool:
        return self.standing.get(fit.label) is fit

    def _name(self, key) -> str:
        """The smallest definition that weight is in."""
        names = [n for n, held in self.holds.items() if any(k == key for k, _ in held)]
        return min(names, key=lambda n: len(self.holds[n]), default="a network")

    def refusal(self, key) -> str:
        net = self._name(key)
        label = self.made[key].label
        if label not in self.session.selections():
            return (f"{net} was fitted by {label}, which is no longer a selection: "
                    f"solve one that trains {net}")
        return f"{net} was fitted by {label}, which is out of date: run {label} again"

    def adopt(self, p):
        """Give a rebuilt program's weights the keys of those they replace."""
        from sel.values import Fn

        p.ev.store.get = lambda slot, store=p.ev.store: self.read(store, slot)
        self._programs.add(p)
        self.pending = False
        defs = set(self.session.names())
        for n, held in list(self.holds.items()):
            if n not in defs:
                del self.holds[n]
                continue
            try:
                net = p[n]
                slots = net.slots(p.ev) if isinstance(net, Fn) else []
            except Exception:                        # it reads a name still to come
                self.pending = True
                continue
            if [s.shape for s in slots] == [shape for _, shape in held]:
                self.keys.update((s.id, k) for s, (k, _) in zip(slots, held))
                continue
            # another network now: not the old one's weights, nor its own first ones
            gone = next((f for k, _ in held if (f := self.made.get(k)) and not self.stands(f)), None)
            for s in slots:
                key = self.keys.setdefault(s.id, s.id)
                if gone is not None:
                    self.made.setdefault(key, gone)
            self.holds[n] = [(self.keys[s.id], s.shape) for s in slots]

    # ------------------------------------------------------------ the record
    def reaches(self, names) -> list[str]:
        """The definitions these names are built from, themselves included, in
        the order they were written."""
        s = self.session
        order = list(dict.fromkeys(s.names()))
        todo, seen = set(names) & set(order), set()
        while todo:
            n = todo.pop()
            seen.add(n)
            todo |= (s._names_in(n) & set(order)) - seen
        return [n for n in order if n in seen]

    def layers(self) -> set[str]:
        from ._session import LAYER
        return {n for (kind, n), src in self.session.blocks.items()
                if kind == "def" and LAYER.match(src)}

    def networks(self, names) -> bool:
        """Do these names come down to a layer?"""
        layers = self.layers()
        return bool(layers and layers & set(self.reaches(names)))

    def makers(self, name: str) -> list:
        """The fits in force that made the weights in `name`."""
        fits = [self.made.get(k) for k, _ in self.holds.get(name, ())]
        return list({id(f): f for f in fits if f is not None and self.stands(f)}.values())

    def settle(self, names, solving: str | None = None) -> set[int]:
        """Solve again what these names rest on, where a change has let it go.
        A failure is the caller's to report, and the next reader meets it too.
        Of fits that rest on each other in a ring, one has to come first: the
        keys that `solving` has to read as the network was made, because their
        fit waits for this one, are returned."""
        s, free = self.session, set()
        if not self.layers():
            return free
        for n in self.reaches(names):
            if (n != solving and n in s.selections() and n not in s._witnesses
                    and n not in s._running and self._trains(n)):
                s.run(n)
            for key, _ in list(self.holds.get(n, ())):
                fit = self.made.get(key)
                if fit is None or self.stands(fit) or fit.label == solving:
                    continue
                if solving is not None and fit.label in s._running:
                    free.add(key)
                    note = (f"{solving} and {fit.label} rest on each other: "
                            f"{solving} starts again from {n} untrained")
                    s.notes += [note] * (note not in s.notes)
                elif fit.label not in s.selections():
                    raise OutOfDate(self.refusal(key))
                else:
                    s.run(fit.label)
        return free

    def _trains(self, label: str) -> bool:
        node = self.session.program[label].node
        return self.networks({label}) and (
            node.bare or any(b.name in self.session.names() for b in node.binds))

    @staticmethod
    def below(fit) -> set[str]:
        """The labels of what this one was solved from, however far down: by
        the weights it read, and by the answers."""
        out, todo = [], [fit]
        while todo:
            f = todo.pop()
            if isinstance(f, Fit):
                under = [r for r in f.rests.values() if r is not None] + [f.witness]
            else:
                under = list(getattr(f, "reads", ()))
            for u in under:
                if not any(u is o for o in out):
                    out.append(u)
                    todo.append(u)
        return {u.label for u in out}

    def solve(self, label: str, node, free: set[int], go):
        """Run `go`, the solve of `label`, noting which weights it reads and
        which it leaves. Nothing is noted unless it succeeds and rests on
        nothing out of date. Returns (witness, its fit)."""
        self.forget()
        p = self.session.program
        own = set() if node.bare else {
            self.keys.get(s.id, s.id) for b in node.binds if b.name in self.session.names()
            for s in getattr(p[b.name], "slots", lambda ev: [])(p.ev)}
        self._log, self._free = {}, lambda k: node.bare or k in own or k in free
        try:
            w = go()
            log = self._log
        finally:
            self._log, self._free = None, lambda key: False
        trained = {k: p.ev.store.values[s.id] for k, s in log.items()
                   if s.name in w.values and s.id in p.ev.store.values}
        rests = {k: self.made.get(k) for k in log if k not in trained}
        for k, f in rests.items():
            if f is not None and not self.stands(f):
                if k not in free:
                    self.session._program = None     # it has published its answer
                    raise OutOfDate(self.refusal(k))
                rests[k] = None
        self._locate(p, set(log))
        return w, Fit(label, w, trained, rests)

    def _locate(self, p, keys: set[int]):
        """Note the definitions these weights are in, by which a rebuilt
        program's are told apart: networks, then functions made of them."""
        from sel.values import Closure, Fn

        left = keys - {k for held in self.holds.values() for k, _ in held}
        for closures in (False, True):
            for n in self.session.names() if left else ():
                f = p.globals.vars.get(n)
                if not isinstance(f, Fn) or isinstance(f, Closure) != closures:
                    continue
                held = [(self.keys.get(s.id, s.id), s.shape) for s in f.slots(p.ev)]
                if left & {k for k, _ in held}:
                    self.holds[n] = held
            left -= {k for held in self.holds.values() for k, _ in held}

    def put(self, fit) -> set[str]:
        """Make this fit's weights the ones its networks hold. Returns the
        solves that rested on other weights than these, and so lapse unless the
        fit was itself solved from them (`below`)."""
        s, lapsed = self.session, self.displaced(fit)
        for k in [k for k, f in self.made.items()
                  if f.label == fit.label and f is not fit and k not in fit.trained]:
            del self.made[k]                         # solved again, without it
            for n in [n for n, held in self.holds.items() if n in s.names()
                      and len(held) and all(self.made.get(j) is None for j, _ in held)]:
                s.notes.append(f"{fit.label} no longer trains {n}, which is untrained")
        self.standing[fit.label] = fit
        self.made.update(dict.fromkeys(fit.trained, fit))
        self.forget()
        return lapsed

    def displaced(self, fit) -> set[str]:
        """The solves in force that rested on other weights than this fit's,
        where its networks do not hold them now."""
        moved = {k for k in fit.trained if self.made.get(k) is not fit}
        return {u for u, f in self.standing.items()
                if u != fit.label and any(f.rests.get(k, fit) is not fit for k in moved)}

    def mark(self) -> bool:
        """Write on each witness in force, as `moved`, the weights it read that
        another solve has changed since: [(network, that solve's label)]. Only
        one of two fits that rest on each other can outlive that. Did any
        witness's list change?"""
        import numpy as np

        changed = False
        for fit in self.standing.values():
            moved = {}
            for k, old in fit.rests.items():
                now = self.made.get(k)
                if now is None or now is old:
                    continue                         # as it was
                if (old is None or not self.stands(now)      # still to be solved again
                        or not np.array_equal(old.trained[k], now.trained[k])):
                    moved[self._name(k), now.label] = True
            changed |= list(moved) != getattr(fit.witness, "moved", [])
            fit.witness.moved = list(moved)
        return changed

    def untrained_by(self, label: str) -> bool:
        """Does this solve read a weight that it does not train? By the record
        of the solve itself, so that no name or helper it goes through counts."""
        if not self.networks({label}):
            return False
        if label not in self.standing:
            self.session.run(label)
        return bool(self.standing[label].rests)

    def resting_on(self, label: str) -> set[str]:
        """The solves in force that read a weight this one made, or one that it
        has made anew since: with it goes what was said of them."""
        def by(f):
            return f is not None and f.label == label
        return {u for u, f in self.standing.items()
                if any(by(r) or by(self.made.get(k)) for k, r in f.rests.items())}

    def forget(self):
        """Drop every value sel has cached from a weight. It keeps one for good
        when a definition reads the weight only through another definition."""
        import sel.nodes as N
        from sel.values import Fn, Selection, Thunk

        if not (layers := self.layers()):
            return
        s = self.session
        above = {n for n in s.names() if layers & set(self.reaches({n}))}
        for p in list(self._programs):
            p.ev.store.values.version += 1
            kept = {n for n in above if n in p.globals.vars
                    and not isinstance(p.globals.vars[n], (Thunk, Fn, Selection))}
            if kept:
                p.ev.bind_defs(p.globals, [d for d in p.stmts
                                           if isinstance(d, N.Def) and d.name in kept])
