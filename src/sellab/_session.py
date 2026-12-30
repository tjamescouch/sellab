"""The sellab session: a live sel program built one definition at a time.

sel itself rightly rejects two definitions of one name; the session keeps
one block per name (redefining replaces, in the block's original position,
so order-sensitive programs stay valid) and rebuilds the Program on every
change -- rebuilding is sub-millisecond, solves are the cost. Witnesses
are cached; a change invalidates the witnesses that textually mention
the changed name, transitively. A definition is free; referencing
its name solves it.
"""
from __future__ import annotations

import contextlib
import re

from ._weights import OutOfDate, Weights


def strip_comment(line: str) -> str:
    """Drop a -- comment, but never inside a string: a csv path may hold
    the marker (my--file.csv)."""
    in_string = False
    for i in range(len(line) - 1):
        if line[i] == '"':
            in_string = not in_string
        elif not in_string and line[i] == "-" and line[i + 1] == "-":
            return line[:i]
    return line


_NAME = re.compile(r"^\s*([A-Za-z_][A-Za-z_0-9]*)")
_INDEXED = re.compile(r"^\s*([A-Za-z_]\w*)\s*\[([^\]]*)\]")


def _split_statements(block: str) -> list[str]:
    """Split a block into top-level sel statements. A statement starts
    at a column-0 nonblank line outside any bracket; indented lines
    (where clauses, continuations) and bracket-open continuations stay
    with the statement above. A single statement comes back whole."""
    chunks, cur, depth = [], [], 0
    for line in block.split("\n"):
        code0 = strip_comment(line)        # a comment-only line never
        starts = (code0 and not line[0].isspace() and depth == 0  # starts one
                  and code0.strip() and not re.match(r"where\b", line))
        if starts and cur:
            chunks.append("\n".join(cur))
            cur = []
        cur.append(line)
        code = strip_comment(line)         # brackets in comments don't count
        for ch in code:
            if ch in "([{":
                depth += 1
            elif ch in ")]}":
                depth = max(0, depth - 1)
    if cur:
        chunks.append("\n".join(cur))
    # drop chunks with no code (all blank, or all comments)
    return [c for c in chunks
            if any(strip_comment(ln).strip() for ln in c.split("\n"))]


def stmt_key(block: str) -> tuple[str, str]:
    """(kind, name) for a top-level sel statement block: h0 = ... is
    ('def', 'h0'); h0 via newton ... is ('via', 'h0'); f(x) = ... is
    ('def', 'f'). Indexed definitions keep their index in the key --
    V[k: 1..K] and its base case V[0] are different statements."""
    lines = block.split("\n")
    while lines and not lines[0].split("--", 1)[0].strip():
        lines.pop(0)                        # leading comments ride along
    body = "\n".join(lines)
    m = _NAME.match(body)
    if not m:
        raise ValueError(f"not a definition: {block[:40]!r}")
    name = m.group(1)
    rest = body[m.end():].lstrip()
    if rest.startswith("via") or rest.startswith("disc"):
        return ("via", name)
    if rest.startswith(":"):
        # a shape declaration (gr : [mr]) is its own statement: it must
        # never fold over a definition of the same name, or a program
        # carrying both (in-file defaults under driver-era declarations)
        # would lose its data on paste while sel.Program(src) keeps it
        return ("decl", name)
    mi = _INDEXED.match(body)
    if mi:
        idx = re.sub(r"\s+", " ", mi.group(2).strip())
        return ("def", f"{name}[{idx}]")
    return ("def", name)


def _free(node, bound=frozenset()) -> set[str]:
    """The names a piece of sel syntax reads from outside itself: not its
    parameters, its binders' variables, its unknowns or its where-definitions."""
    import sel.nodes as N

    if isinstance(node, (tuple, list)):
        return set().union(*(_free(x, bound) for x in node))
    if isinstance(node, N.Name):
        return {node.id} - bound
    if isinstance(node, N.Binder):
        return _free_binder(node, bound)
    mine: set[str] = set()
    if isinstance(node, N.Lambda):
        mine |= set(node.params)
    elif isinstance(node, (N.Def, N.Module)):
        # V[k: 1..K] and x[t] = ... name their own index; x[0] reads nothing
        for p in (node.params or ()) + (getattr(node, "index", None) or ()):
            p = getattr(p, "name", None) or getattr(p, "id", None) or p
            mine |= {p} if isinstance(p, str) else set()
        mine |= {d.name for d in node.where} | {d.name for d in getattr(node, "decls", ())}
        if isinstance(node.body, N.Binder) and node.body.kind in CHOOSES:
            mine |= _inline_unknowns((node.body, node.where))
    return _free(_parts(node), bound | mine)


LAYER = re.compile(r"\s*[A-Za-z_]\w*\s*\([^()]*\)\s*\?")     # lin(n, m) ? W[m, n] = ...
CHOOSES = ("argmin", "argmax", "min", "max")       # the binders that solve


def _free_binder(node, bound) -> set[str]:
    """A binder's variables hold in its body. A range, a distribution and a
    temperature are read outside it, except that a draw sees earlier draws."""
    import sel.nodes as N

    reads, mine = set(), set()
    for b in node.binds:
        names = set(getattr(b, "names", None) or (b.name,))
        if isinstance(b, N.BindIn):
            reads |= _free(b.domain, bound)
        elif isinstance(b, N.BindDraw):
            reads |= _free(b.dist, bound | mine)
        elif isinstance(b, N.BindVar) and node.kind == "grad":
            reads |= names - bound              # the gradient is taken there
        mine |= names
    if node.kind in CHOOSES:
        mine |= _inline_unknowns(node.body)
    inside = [_parts(b) for b in node.binds if not isinstance(b, (N.BindIn, N.BindDraw))]
    return (reads | _free(node.temp, bound)
            | _free((*inside, node.body, node.constraints), bound | mine))


def _inline_unknowns(node) -> set[str]:
    """The ?w of a selection's body, but not those of a selection inside it."""
    import sel.nodes as N

    if isinstance(node, N.Param):
        return {node.name}
    out: set[str] = set()
    for x in node if isinstance(node, (tuple, list)) else _parts(node):
        if not (isinstance(x, N.Binder) and x.kind in CHOOSES):
            out |= _inline_unknowns(x)
    return out


def _parts(node) -> tuple:
    import dataclasses
    if not dataclasses.is_dataclass(node):
        return ()
    return tuple(getattr(node, f.name) for f in dataclasses.fields(node))


def names_read(expr: str) -> set[str]:
    """The names an expression reads: not an index, a parameter or an unknown
    that it binds itself."""
    from sel.parser import parse_expr
    try:
        return _free(parse_expr(expr))
    except Exception:                        # more than it reads, never less
        return set(re.findall(r"[A-Za-z_]\w*", expr))


class FollowResult:
    """What a warm continuation collected: one entry per value."""

    def __init__(self, target: str, name: str, expr: str | None = None,
                 ref: str | None = None):
        self.target, self.name, self.expr, self.ref = target, name, expr, ref
        self.values: list[float] = []
        self.witnesses: list = []
        self.objectives: list[float] = []
        self.converged: list = []
        self.evals: list = []
        self.refs: list[float] = []
        self.expr_reads: list[list] = []      # per value: the other solves
        self.ref_reads: list[list] = []       # that expr and ref read

    def reads_note(self) -> str:
        """What expr and ref read beside the swept solve, when that is not
        plainly converged: `w + a reads bad (NOT CONVERGED)`."""
        from selplot._inspect import verdict_of
        said = []
        for text, steps in ((self.expr, self.expr_reads), (self.ref, self.ref_reads)):
            poor = dict.fromkeys(f"{u.label} ({v})" for us in steps for u in us
                                 if (v := verdict_of(u)) != "converged")
            if poor:
                said.append(f"{text} reads {', '.join(poor)}")
        return "; ".join(dict.fromkeys(said))

    def ref_stalled(self) -> bool:
        from selplot._inspect import standing
        return any(standing(u) is False for us in self.ref_reads for u in us)

    def __repr__(self):
        ok = sum(1 for c in self.converged if c is True)
        return (f"<follow {self.target}: {self.name} over "
                f"{len(self.values)} values, {ok} converged>")


def base_name(key_name: str) -> str:
    """The sel-level name behind a block key: V for V[k: 1..K]."""
    return key_name.split("[", 1)[0]


class Session:
    def __init__(self, data=None, config=None):
        self.base_dir = None   # where relative csv()/text() paths resolve; set by load()
        self.blocks: dict[tuple[str, str], str] = {}   # (kind, name) -> source
        self.order: list[tuple[str, str]] = []
        self.data = dict(data or {})
        self.config = config
        self.warm = False
        self._program = None
        self._witnesses: dict[str, object] = {}
        self._starts: dict[str, dict] = {}             # for :warm re-solves
        self._user_starts: dict[str, object] = {}      # :start projections
        self._start_exprs: dict[str, str] = {}         # :start source exprs
        self._running: set[str] = set()                # prerequisite-chain guard
        self._weights = Weights(self)                  # who made each network's weights
        self._failed_starts: dict[str, str] = {}       # unknown -> why it failed
        self.notes: list[str] = []                     # loud-failure lines; the
        # REPL drains these after each solve so a dropped or failed start
        # is said WHERE the default-start solve happens (sellab review)
        self.artifacts: dict[str, object] = {}         # name -> Artifact; one
        # ordered collection of every tensor the session has produced
        # (solved unknowns, bound data), for the REPL's :step / :rotate
        self._fixed_runs: dict[str, object] = {}       # fn@Qm.n -> FixedRun
        self._where_regs: dict[str, tuple[str, object]] = {}  # reg -> (owner, array)
        self._last_use_note: str = ""
        for k, v in self.data.items():                 # data handed to the
            self._record_data_artifact(k, v)           # constructor counts too

    # ------------------------------------------------------------- program
    @property
    def source(self) -> str:
        return "\n".join(self.blocks[k] for k in self.order) + "\n"

    def _invalidate(self, name: str | None = None):
        """The program always rebuilds; witnesses survive unless `name`
        (or anything depending on it, textually and transitively) is one
        of theirs. define() of a brand-new name keeps every witness --
        sel is define-before-use, so nothing existing can mention it."""
        if name is None:
            self._program = None
            self._where_regs.clear()
            self._drop(list(self._witnesses))
            self._program = None
            return
        # compute the dependents FIRST: _published_names may rebuild the
        # program to read parsed binds, and that rebuild republishes the
        # still-cached witnesses -- nulling the program before deleting
        # them would leave a fresh program carrying the stale values
        affected = self._dependents(name)
        for rname, (owner, _) in list(self._where_regs.items()):
            if owner in affected or rname in affected:
                del self._where_regs[rname]
        self._drop(n for n in list(self._witnesses) if n in affected)
        self._program = None

    def _drop(self, labels, keep=()):
        """Let these answers go, and every other that was solved from one: by a
        name it reads, or by the weights of a network it reads. The one place a
        solve lapses; only solving it again brings it back. `keep` are a newer
        answer and all it was solved from, which outlive it."""
        for label in self._lapsing(labels, keep):
            self._witnesses.pop(label).out_of_date = True
            self._weights.standing.pop(label, None)
        self._age_artifacts()

    def _lapsing(self, labels, keep) -> set[str]:
        """The answers in force that go when these do."""
        out, todo = set(), {n for n in labels if n in self._witnesses} - set(keep)
        while todo:
            label = todo.pop()
            out.add(label)
            above = self._weights.resting_on(label) | self._dependents(label)
            todo |= {n for n in self._witnesses if n in above} - out - set(keep)
        return out

    def rests(self, expr: str, reads) -> bool:
        """Is this still what the expression reads, and none of it let go?"""
        return ({id(w) for w in self.sources(names_read(expr))} <= {id(w) for w in reads}
                and not any(getattr(w, "out_of_date", False) for w in reads))

    def _age_artifacts(self):
        """Mark the tensors that a solve or a register no longer in force left
        behind: they stay in the walk, and say so."""
        import copy
        for key, art in list(self.artifacts.items()):
            if art.stale is not None:
                continue
            if art.expr is not None:                 # a register of that call
                owner, _, reg = key.partition(".")
                now = self.sources(names_read(art.expr))
                if reg in self._where_regs and [id(w) for w in now] == [id(w) for w in art.reads]:
                    continue
                if self._where_regs.get(reg, ("",))[0] == owner:
                    del self._where_regs[reg]
                label = ""
            elif art.origin.startswith("solve ") and any(
                    getattr(w, "out_of_date", False) for w in art.reads):
                label = art.reads[0].label
            else:
                continue
            old = copy.copy(art)                     # a new one: the viewer is told
            old.stale, old.origin = label, art.origin + ", out of date"
            self.artifacts[key] = old

    def artifact(self, key: str):
        """The tensor of that name, solved for again if a change has let it go."""
        art = self.artifacts[key]
        if art.stale and art.stale in self.selections():
            self.run(art.stale)
            art = self.artifacts[key]
        if art.stale is not None:
            raise OutOfDate(f"{key} is out of date: " + (
                f"{art.stale} no longer gives it" if art.stale else "evaluate it again"))
        return art

    def _published_names(self, label: str) -> set[str]:
        """The unknowns a selection binds: the names its solve publishes,
        hence the names through which other blocks depend on it. Read
        from the parsed program -- the regex it replaces missed inline
        ?w unknowns and any binder after a shaped one, so downstream
        witnesses kept stale values. The regex remains as the fallback
        for a program that does not parse mid-edit; it over-approximates,
        which only widens invalidation, the safe direction."""
        out: set[str] = set()
        src = self.blocks.get(("def", label), "")
        # inline unknowns (?w) are not in the parsed binds: scan for them
        # in the source either way
        for m in re.finditer(r"\?([A-Za-z_]\w*)", src):
            out.add(m.group(1))
        try:
            p = self.program
            if label in p.selections():
                return out | {b.name for b in p[label].node.binds}
        except Exception:
            pass
        for m in re.finditer(r"@\+?\[((?:[^\[\]]|\[[^\]]*\])*)\]", src):
            depth, part, parts = 0, "", []
            for ch in m.group(1) + ",":
                if ch == "," and depth == 0:
                    parts.append(part)
                    part = ""
                    continue
                depth += ch == "["
                depth -= ch == "]"
                part += ch
            for part in parts:
                head = part.split(":")[0].strip()
                if re.fullmatch(r"[A-Za-z_]\w*", head):
                    out.add(head)
        return out

    def _answers(self, label: str) -> set[str]:
        """The names its solve publishes, but not the networks it trains: those
        are definitions, and who reads a weight of one is on record."""
        return {n for n in self._published_names(label)
                if n not in self.names() or not self._weights.networks({n})}

    def _solve_for(self, mentioned) -> bool:
        """Solve what these names still need: a selection that publishes one,
        and every fit of a network that nobody has fitted yet. Of a network
        that has been fitted, `Weights.settle` solves the fit in force and no
        other. Was there any?"""
        w = self._weights

        def gives(label):
            return self._answers(label) | {label} | {
                n for n in self._published_names(label)
                if not any(w.made.get(k) for k, _ in w.holds.get(n, ()))}
        need = [n for n in self.selections() if n not in self._witnesses
                and n not in self._running and mentioned & gives(n)]
        for n in need:
            if n not in self._witnesses and n not in self._running:
                self.run(n)
        return bool(need)

    def _dependents(self, name: str) -> set[str]:
        """Names whose blocks depend on `name`, transitively -- including
        through the unknowns a selection publishes (h1 that mentions u0
        depends on the h0 that binds u0). Textual word-boundary search
        over-approximates real dependence, the safe direction -- but not
        for a layer: a new global `b` is not the `b` it declares, and the
        fit of a network made of it still stands."""
        affected = {name} | self._answers(name)
        known: dict[str, set[str]] = {}

        def reads(base):
            if base not in known:
                known[base] = self._names_in(base)
            return known[base]

        changed = True
        while changed:
            changed = False
            words = [re.escape(a) for a in affected]
            pat = re.compile(r"\b(" + "|".join(words) + r")\b")
            for (kind, n), src in self.blocks.items():
                base = base_name(n)
                if base in affected:
                    continue
                if (reads(base) & affected) if LAYER.match(src) else pat.search(src):
                    affected.add(base)
                    affected |= self._answers(base)
                    changed = True
        return affected

    @property
    def program(self):
        if self._program is None:
            import sel
            self._program = sel.Program(self.source, data=self.data or None,
                                        config=self.config,
                                        base_dir=self.base_dir)
            self._republish()
            self._weights.adopt(self._program)
        return self._program

    def _republish(self):
        """Publications live in a Program's own scope and die with it; a
        rebuild re-publishes every surviving witness's values as frozen
        snapshots, so u0(0.5) keeps working after an unrelated edit."""
        from ._frozen import freeze

        p = self._program
        for w in self._witnesses.values():
            for name, val in getattr(w, "values", {}).items():
                if name in p.globals.vars:
                    continue                      # a real definition wins
                frozen = freeze(val)
                if frozen is not None:
                    p.scope.vars[name] = frozen
                    p._published.add(name)
        for rname, (_, val) in self._where_regs.items():
            if rname in p.globals.vars or rname in p.scope.vars:
                continue                          # definitions, data, witnesses win
            frozen = freeze(val)
            if frozen is not None:
                p.scope.vars[rname] = frozen
                p._published.add(rname)

    # ----------------------------------------------------------- mutation
    @contextlib.contextmanager
    def _all_or_nothing(self):
        """What happens inside this block lands whole or not at all: on any
        failure every table of the session is what it was. The program is
        rebuilt from them, because a live bind may have touched it."""
        tables = ("blocks", "order", "data", "_witnesses", "_where_regs", "_starts",
                  "_user_starts", "_start_exprs", "_failed_starts", "artifacts", "notes")
        held = {t: getattr(self, t).copy() for t in tables}
        held |= {"base_dir": self.base_dir, "config": self.config}
        weights = self._weights.snapshot()
        try:
            yield
        except BaseException:
            vars(self).update(held)
            self._weights.restore(weights)
            for w in self._witnesses.values():
                w.out_of_date = False
            self._program = None
            raise

    def try_define(self, block: str) -> tuple[str, str]:
        """define(), with the whole program built at once, so the REPL can
        offer a continuation prompt instead of keeping a broken block."""
        with self._all_or_nothing():
            key = self._define(block)
            self.program                     # build now
        return key

    def define(self, block: str) -> tuple[str, str]:
        """Add or replace one top-level statement. Replacement keeps the
        original position, so later definitions still see it. A block
        that starts with `where` attaches to the definition above it,
        as in a sel file. A block holding several top-level statements
        (a def and its via line pasted together) is split and each is
        defined in turn, so set_start can still find the via line;
        the last statement's key is returned. A block that does not parse
        changes nothing. One that parses may still name something that is
        not defined yet; try_define takes it too."""
        from sel.parser import parse
        with self._all_or_nothing():
            key = self._define(block)
            parse(self.blocks[key] if re.match(r"\s*where\b", block) else block)
        return key

    def _define(self, block: str) -> tuple[str, str]:
        """define() without the check that the block parses."""
        if re.match(r"\s*where\b", block):
            return self._attach_where(block)
        chunks = _split_statements(block)
        if not chunks:
            raise ValueError("nothing to define: the block is only comments")
        if len(chunks) > 1:
            key = None
            for c in chunks:
                key = self._define(c)
            return key
        key = stmt_key(block)
        if key[0] == "def":
            # a scalar V replaces the whole indexed family V[...], and an
            # indexed V[...] replaces a scalar V: sel would otherwise see
            # two definitions of one name and reject every later line
            indexed = "[" in key[1]
            base = base_name(key[1])
            for k2 in [k for k in self.order
                       if k[0] == "def" and k != key
                       and base_name(k[1]) == base and ("[" in k[1]) != indexed]:
                self.order.remove(k2)
                del self.blocks[k2]
                self._invalidate(base)
        new = key not in self.blocks
        if not new and self.blocks[key] == block.rstrip():
            return key                      # a true no-op changes nothing
        if new:
            self.order.append(key)
        self.blocks[key] = block.rstrip()
        if key[0] == "via":
            # a strategy change re-solves its target (and whatever chains
            # on it) even when the via line is brand new
            self._invalidate(key[1])
        elif new and (base_name(key[1]) in self.data or any(
                re.search(rf"\b{re.escape(base_name(key[1]))}\b", src)
                for k2, src in self.blocks.items() if k2 != key)):
            # not actually a brand-new name to the program: it shadows a
            # :data symbol or a builtin some block already uses (sin),
            # so whatever mentions it re-solves
            self._invalidate(base_name(key[1]))
        elif new and self._weights.pending:
            self._program = None            # a network may have waited for this name
        elif new and self._program is not None:
            # bind into the live program: same evaluator, same store, so
            # published solutions stay visible -- the REPL's core move
            # (solve h0, then define h1 chaining on it). On any failure,
            # fall back to a rebuild.
            try:
                self._bind_live(self.blocks[key])
            except Exception:
                self._program = None
        elif new:
            pass                            # program builds lazily
        else:
            self._invalidate(base_name(key[1]))
        return key

    def _attach_where(self, block: str) -> tuple[str, str]:
        """A bare `where ...` block belongs to the last definition, the
        way an indented where line belongs to its statement in a file."""
        last = next((k for k in reversed(self.order) if k[0] == "def"), None)
        if last is None:
            raise ValueError("a where line needs a definition above it")
        text = "\n".join("  " + ln.strip() for ln in block.splitlines())
        self.blocks[last] = self.blocks[last] + "\n" + text
        self._invalidate(base_name(last[1]))
        return last

    def _bind_live(self, block: str):
        import sel.nodes as N
        from sel.parser import parse
        from sel.values import Thunk

        p = self._program
        for stmt in parse(block):
            if isinstance(stmt, N.Def):
                # a user definition replaces any publication of the name
                if stmt.name in p.scope.vars:
                    del p.scope.vars[stmt.name]
                    p._published.discard(stmt.name)
                p.ev.bind_defs(p.globals, [stmt])
                p.stmts.append(stmt)
                v = p.globals.vars.get(stmt.name)
                if isinstance(v, Thunk) and v.node is not None:
                    p.def_origin[stmt.name] = v.node
            elif isinstance(stmt, N.Strategy):
                p.strategies.setdefault(stmt.target, []).append(stmt)
                p.stmts.append(stmt)
            else:
                raise ValueError("only definitions and via lines bind live")

    def load(self, path) -> list[tuple[str, str]]:
        """Load a .sel file as individual blocks (top-level statements
        start at column 0; continuation lines are indented). A sidecar
        (file.sel.yaml) is picked up the way sel's own loader picks it
        up."""
        import os
        text = open(path).read()             # fails before any state moves
        # one bad line must not poison the session: the load is all or
        # nothing, and a failed load does not capture base_dir
        with self._all_or_nothing():
            # relative csv()/text()/npz() paths resolve beside the FIRST
            # loaded file, matching sel.load's multi-file rule; later :loads
            # join the same program and keep its root
            if self.base_dir is None:
                self.base_dir = os.path.dirname(os.path.abspath(str(path))) or None
                self._invalidate()
            sidecar = f"{path}.yaml"
            if os.path.exists(sidecar):
                self.config = sidecar
                self._invalidate()
            keys = []
            block: list[str] = []
            for line in text.splitlines():
                bare = strip_comment(line).rstrip()
                if not bare.strip():
                    continue
                if not line[0].isspace() and block:
                    keys.append(self._define("\n".join(block)))
                    block = []
                block.append(bare)
            if block:
                keys.append(self._define("\n".join(block)))
            self.program                     # the whole file must build
        return keys

    def set_data(self, name: str, value, reads=()):
        """Bind a value. `reads` are the witnesses it was taken from, whose
        verdicts it keeps."""
        self.data[name] = value
        self._invalidate(name)
        self._record_data_artifact(name, value, reads)

    def _record_data_artifact(self, name, value, reads=()):
        # scalars join the walk too: they print when stepped to
        import numpy as np
        from ._image import Artifact
        try:
            arr = np.asarray(value)
            if arr.dtype == object:
                return
        except Exception:
            return
        from selplot._inspect import verdict_of
        said = [f"{w.label} ({v})" for w in reads if (v := verdict_of(w)) != "converged"]
        self.artifacts[f"data.{name}"] = Artifact(
            f"data.{name}", arr, origin="data" + (f", from {', '.join(said)}" if said else ""))
        self.artifacts[f"data.{name}"].reads = tuple(reads)

    def load_traces(self, path):
        """Load scaled fixed-point and float traces written by sel2rtl
        (`*_traces.npz` file or directory of them) into the session's data
        and artifacts. See `_traces.read_traces` for the index-0 convention."""
        from ._traces import read_traces
        bundle = read_traces(path)
        for k, v in bundle.data.items():
            self.set_data(k, v)
        self.artifacts.update(bundle.artifacts)
        return bundle

    def use(self, name: str):
        """Bind a registered dataloader's dict: plain keys as data, keys
        spelled "start <unknown>" as starting iterates. If `name` is an
        existing `*_traces.npz` file or a directory containing trace files,
        loads those traces instead. The gallery's `:use <name>` fences
        land here."""
        import pathlib
        import numpy as np

        from . import _data
        p = pathlib.Path(name).expanduser()
        if not p.is_absolute() and self.base_dir:
            cand = pathlib.Path(self.base_dir) / p
            if cand.exists():
                p = cand
        if name not in _data.REGISTRY and (
            (p.is_file() and p.suffix == ".npz")
            or (p.is_dir() and any(p.glob("*_traces.npz")))
        ):
            bundle = self.load_traces(p)
            self._last_use_note = bundle.summary
            return list(bundle.data), []
        self._last_use_note = ""
        d = _data.load(name)
        bound, starts = [], []
        for k, v in d.items():
            if k.startswith("start "):
                n = k.split(None, 1)[1]
                self._user_starts[n] = np.asarray(v, dtype=float)
                self._start_exprs[n] = f"(:use {name})"
                starts.append(n)
                label = next((s2 for s2 in self.selections()
                              if n in self._published_names(s2)), None)
                if label is not None:
                    self._invalidate(label)
            else:
                self.set_data(k, v)
                bound.append(k)
        return bound, starts

    def set_start(self, name: str, expr: str):
        """A starting iterate for an unknown -- how a saddle at zero is
        escaped without leaving the REPL. A function unknown's start is a
        sel expression over the integral's variables, projected onto its
        Chebyshev discretization (degrees from the via line, domain from
        the integral: schrodinger, bec). An array or scalar unknown's
        start is any sel expression of the right shape, evaluated as it
        stands (:start x = [1.0, 0.0])."""
        try:
            return self._set_start(name, expr)
        except Exception as ex:
            # remember the failure: the next solve of this unknown says
            # loudly that it runs from the DEFAULT start
            self._failed_starts[name] = str(ex).splitlines()[0][:120]
            raise

    def _set_start(self, name: str, expr: str):
        self._failed_starts.pop(name, None)
        try:
            label, _ = self._disc_of(name)
        except Exception:
            # no disc line: an array/scalar unknown. Evaluate the
            # expression directly; the label is whichever selection
            # binds this name.
            import numpy as np
            coeffs = np.asarray(self.program.ev.value(self.eval(expr)))
            label = next((n for n in self.selections()
                          if name in self._published_names(n)), None)
            if label is None:
                raise ValueError(f"no selection binds '{name}'")
            self._user_starts[name] = coeffs
            self._start_exprs[name] = expr
            self._invalidate(label)
            return coeffs
        coeffs = self._project_start(name, expr)
        self._user_starts[name] = coeffs
        self._start_exprs[name] = expr
        # the start seeds the NEXT solve of that selection; whatever
        # chains on the selection's published values re-solves too
        self._invalidate(label)
        return coeffs

    def _start_is_projection(self, name: str) -> bool:
        """True when `name` is a function unknown (has a disc line), so
        its start was Chebyshev-projected rather than evaluated."""
        try:
            self._disc_of(name)
            return True
        except Exception:
            return False

    def _project_start(self, name: str, expr: str):
        import numpy as np
        from numpy.polynomial import chebyshev as Ch

        import selplot

        label, ncoef = self._disc_of(name)
        degs = [n - 1 for n in ncoef]            # cheb(n) = n coefficients
        names, doms = self._int_axes(label)
        self._weights.settle(names_read(expr) - set(names))
        f = selplot.sel_lambda(self.program, expr, *names)
        pts = [np.cos(np.pi * np.arange(d + 1) / d) for d in degs]
        grids = np.meshgrid(*[0.5 * (b - a) * p + 0.5 * (b + a)
                              for p, (a, b) in zip(pts, doms)], indexing="ij")
        vals = np.asarray(f(*grids), dtype=float)
        for axis, (x, d) in enumerate(zip(pts, degs)):
            vals = np.apply_along_axis(lambda v: Ch.chebfit(x, v, d), axis, vals)
        return vals

    def _strategy(self, label: str):
        """The parsed via line `label` is solved with (a sidecar's entry
        wins, as in sel), or None."""
        from sel.parser import parse
        p = self.program
        via = (getattr(p, "config", None) or {}).get("via", {}).get(label)
        if via is not None:
            return parse(f"{label} via {via}")[0]
        return (p.strategies.get(label) or [None])[0]

    def _basis(self, label: str) -> dict[str, tuple[tuple[int, ...], bool]]:
        """{function unknown: (Chebyshev terms per variable, whether the via
        line gives them)}. sel's own default is 24 for one or two variables;
        for more it asks for a disc clause."""
        import sel.nodes as N

        p, stmt = self.program, self._strategy(label)
        given = {o.target: o.value.args for o in (stmt.options if stmt else ())
                 if o.key == "disc" and getattr(getattr(o.value, "fn", None), "id", "") == "cheb"}
        out = {}
        for b in p[label].node.binds:
            ty = getattr(b, "type", None)
            if not isinstance(ty, N.TFun):
                continue
            arity = len(ty.arg.items) if isinstance(ty.arg, N.TTuple) else 1
            if b.name in given:
                ns = [int(p.ev.value(p.ev.eval(a, p.scope))) for a in given[b.name]]
                # cheb(8) for a function of two variables is 8 for each
                out[b.name] = (tuple((ns + ns[:1] * arity)[:arity]), True)
            elif arity <= 2:
                out[b.name] = ((24,) * arity, False)
        return out

    def _disc_of(self, uname: str) -> tuple[str, tuple[int, ...]]:
        """(selection label, Chebyshev terms per variable) for a function
        unknown; a selection whose via line sizes it comes first."""
        found = [(not given, n, sizes) for n in self.selections()
                 for u, (sizes, given) in self._basis(n).items() if u == uname]
        if not found:
            raise ValueError(f"no selection solves for a function '{uname}' "
                             f"of known size (disc {uname}: cheb(...))")
        _, label, sizes = min(found, key=lambda f: f[0])
        return label, sizes

    def _int_axes(self, label: str) -> tuple[list[str], list[tuple[float, float]]]:
        """The selection's integral variables and their domains. The
        integral may sit in a helper the selection calls (res(v, lam) with
        the int inside res), so definitions are followed breadth-first:
        the selection's own body wins over anything a helper holds."""
        import sel.nodes as N
        from sel.evaluator import walk
        from sel.parser import parse

        p = self.program
        defs = {}
        for st in parse(self.source):
            if isinstance(st, N.Def):
                defs[st.name] = st

        queue, seen = [p[label].node.body], set()
        while queue:
            body, nxt = queue.pop(0), []
            for nn in walk(body):
                if isinstance(nn, N.Binder) and nn.kind == "int":
                    names, doms = [], []
                    try:
                        for b in nn.binds:
                            dom = p.ev.eval(b.domain, p.scope)
                            names.append(b.name)
                            doms.append((float(p.ev.value(dom.lo)),
                                         float(p.ev.value(dom.hi))))
                        return names, doms
                    except Exception:
                        continue        # a locally-scoped domain; keep looking
                if isinstance(nn, N.Name) and nn.id in defs and nn.id not in seen:
                    seen.add(nn.id)
                    nxt.append(defs[nn.id])
            queue.extend(nxt)
        raise ValueError(
            f"'{label}' has no integral to read a domain from, in its body or "
            f"the helpers it calls; no start was set -- give it on the via "
            f"line instead (... start v: f)")

    # ------------------------------------------------------------ solving
    def names(self) -> list[str]:
        return [base_name(n) for (k, n) in self.order if k == "def"]

    def selections(self) -> list[str]:
        return list(self.program.selections())

    def run(self, name: str, start: dict | None = None):
        """Solve a selection (cached). An explicit `start` -- unknown
        name to iterate -- forces a fresh solve seeded by it, through
        the session's cache and invalidation, winning over :start and
        :warm seeds for the names it covers (sellab review: warm
        continuation needed program.run before this existed)."""
        if name not in self.selections():
            if name in self.names():
                raise ValueError(
                    f"'{name}' is not a selection; use eval('{name}') to evaluate it")
            known = ", ".join(self.selections()) or "none"
            raise ValueError(f"unknown selection '{name}' (selections: {known})")
        if name in self._witnesses:
            w = self._witnesses[name]
            # with warm starts on, asking again for a solve that did not
            # certify retries it from its own last iterate -- the
            # lbfgs-restart idiom (clear the curvature memory, go again)
            # as one more press of the same key. That covers converged
            # False (a stall) and converged None (an iteration budget
            # spent, adam ladders): re-pressing continues the training.
            # A converged witness stays cached.
            if start is None and not (self.warm and w.converged is not True):
                if self._make_current(w):
                    return w
        else:
            w = None
        # a selection whose source mentions names published by OTHER
        # selections (orthogonality constraints, warm chains) needs those
        # solves first; re-solve invalidated prerequisites in definition
        # order rather than leaking "u0 is not a function". A name this
        # selection binds itself is not a prerequisite -- two selections
        # that bind the same unknown name (plain/schmitt both binding h)
        # otherwise chase each other forever -- and a cycle among
        # genuinely distinct names is broken by the in-progress set.
        block = self.blocks.get(("def", name), "")
        mentioned = (set(re.findall(r"[A-Za-z_]\w*", block))
                     - self._published_names(name))
        self._running.add(name)
        try:
            self._solve_for(mentioned)
            node = self.program[name].node
            free = set()
            if not node.bare:                 # `@ body` trains what it reads
                free = self._weights.settle(self._names_in(name) - {name}, solving=name)

            def go(seed):
                return self._weights.solve(
                    name, node, free, lambda: self.program.run(name, start=seed or None))
            unknowns = {b.name for b in node.binds}
            for uname in list(self._start_exprs):
                # a :start given as an expression follows the unknown's
                # CURRENT discretization: a later via retype would
                # otherwise feed stale-shaped coefficients
                if re.search(rf"\b{re.escape(uname)}\b", self._start_exprs[uname]):
                    continue   # :start h = h(t) took the h of that moment
                if uname in unknowns and self._start_is_projection(uname):
                    # only a PROJECTED start re-projects; an array
                    # unknown's start was evaluated once and stands
                    try:
                        self._user_starts[uname] = self._project_start(
                            uname, self._start_exprs[uname])
                    except Exception as ex:
                        # a start that no longer projects is dropped, not
                        # silently left stale-shaped (sellab review) --
                        # and the drop is said out loud, where the
                        # default-start solve happens
                        self._user_starts.pop(uname, None)
                        self._start_exprs.pop(uname, None)
                        self.notes.append(
                            f"the start for {uname} no longer projects and "
                            f"was dropped ({str(ex).splitlines()[0][:80]}); "
                            f"{name} solves from the DEFAULT start")
            for uname in unknowns & set(self._failed_starts):
                if uname not in self._user_starts and (start or {}).get(uname) is None:
                    self.notes.append(
                        f"{uname} solves from the DEFAULT start -- the :start "
                        f"on it failed ({self._failed_starts[uname]})")
            seed = {k: v for k, v in self._user_starts.items() if k in unknowns}
            if self.warm:
                seed = {**seed, **(self._starts.get(name) or {})}
            if start:
                # the caller's start wins for the names it covers
                seed = {**seed, **{k: v for k, v in start.items()
                                   if k in unknowns}}
            replaced = w
            try:
                w, fit = go(seed)
            except OutOfDate:
                raise
            except Exception:
                warm_part = self._starts.pop(name, None) if self.warm else None
                if not warm_part:
                    raise
                # a warm start whose shape a redefinition outgrew: drop
                # it and solve fresh rather than losing the session
                seed = {k: v for k, v in self._user_starts.items()
                        if k in unknowns}
                if start:
                    seed = {**seed, **{k: v for k, v in start.items()
                                       if k in unknowns}}
                w, fit = go(seed)
        finally:
            self._running.discard(name)
        if w.converged is not None:        # grid and nelder return numpy's
            w.converged = bool(w.converged)   # booleans, which `is` nothing
        lapsed = self._weights.put(fit)
        # noted now: another solve may take over a name this one read
        w.reads = self.reads_of(name, w)
        self._witnesses.pop(name, None)       # the newest answer is last: a
        self._witnesses[name] = w             # rebuild publishes in this order
        self._record_artifacts(name, w)
        self._starts[name] = self._warm_start(w)
        if replaced is not None:
            # a re-solve (a warm retry, a changed start) moves the
            # published values: whatever chained on them re-solves
            replaced.out_of_date = True
            lapsed |= self._dependents(name)
        self._lapse(lapsed, fit)
        return w

    def _mark(self):
        """Say of every answer in force which networks have moved under it."""
        if self._weights.mark():
            for label, w in self._witnesses.items():
                self._record_artifacts(label, w)

    def _lapse(self, labels, fit):
        """Let go what rested on the answers this fit has just replaced. The
        fit stays, and so does all it was solved from: were one of those let
        go, the fit would have nothing to stand on. That happens only where
        they rest on each other, and `_mark` says it of the older one."""
        keep = {fit.label} | self._weights.below(fit)
        if self._lapsing(labels, keep):
            self._drop(labels, keep)
            self._program = None              # sel keeps their answers too
        else:
            self._age_artifacts()
        self._mark()

    def _make_current(self, w) -> bool:
        """Selections may share an unknown's name (denoise's five all solve
        for u). Asking for one again makes its answer the one expressions
        read, as solving it did the first time, and puts the weights it left
        back into a network that another has trained since. Frozen, because the
        program may have been rebuilt since the solve. False, and nothing is
        changed, where that would let go the fit that holds a network this one
        reads: it has to be solved again, on what that network comes to."""
        from ._frozen import freeze
        fit = self._weights.standing.get(w.label)
        if fit is not None and any(self._weights.made.get(k) is not fit for k in fit.trained):
            held = [f for k in fit.rests if (f := self._weights.made.get(k)) is not None]
            keep = {fit.label} | self._weights.below(fit)
            gone = self._lapsing(self._weights.displaced(fit), keep)
            if any(f.label in gone or not self._weights.stands(f) for f in held):
                return False
            self._lapse(self._weights.put(fit), fit)
        p = self.program
        self._witnesses[w.label] = self._witnesses.pop(w.label)
        for name, val in (getattr(w, "values", None) or {}).items():
            if "." not in name and (name in p._published or not p.globals.has(name)):
                frozen = freeze(val)
                if frozen is not None:
                    p.scope.vars[name] = frozen
                    p._published.add(name)
        return True

    def sources(self, names, solving=None) -> list:
        """The witnesses whose answers these names read, directly or through
        the session's definitions. An unknown that several selections solve
        for belongs to the one asked for last, as it does in an expression.
        Data taken from a solve, and a register a function left behind, count
        as reading what they came from, and a network as reading the solve
        that trained it. `solving` is the witness that is asking: weights it
        trained itself are its own unknowns."""
        defs = {base_name(k) for (kind, k) in self.blocks if kind == "def"}
        found: list = []
        todo, seen = set(names), set()
        while todo:
            n = todo.pop()
            seen.add(n)
            if n in self._witnesses:
                found.append(self._witnesses[n])
            elif n in defs:
                todo |= self._names_in(n) - seen
                found += [f.witness for f in self._weights.makers(n)
                          if solving is None or f.label != solving.label]
            elif n in self.data:
                found += getattr(self.artifacts.get(f"data.{n}"), "reads", ())
            else:
                for w in reversed(self._witnesses.values()):
                    if n in (getattr(w, "values", None) or {}):
                        found.append(w)
                        break
                else:
                    if n in self._where_regs:
                        todo |= {self._where_regs[n][0]} - seen
        # in the order they were solved, those the session let go of first
        at = {id(w): i for i, w in enumerate(self._witnesses.values())}
        return sorted({id(w): w for w in found}.values(), key=lambda w: at.get(id(w), -1))

    def reads_of(self, name: str, w=None) -> list:
        """The witnesses the solve of `name`, whose own answer is `w`, starts
        from."""
        return self.sources(self._names_in(name) - {name}, solving=w)

    def _names_in(self, name: str) -> set[str]:
        """What the definition of `name` reads from outside itself."""
        from sel.parser import parse
        src = "\n".join(s for (kind, k), s in self.blocks.items()
                        if kind == "def" and base_name(k) == name)
        try:
            return _free(parse(src))
        except Exception:                    # more than it reads, never less
            return set(re.findall(r"[A-Za-z_]\w*", src))

    def _record_artifacts(self, label: str, w):
        """Every tensor the solve produced joins the session's one
        artifact collection, keyed label.unknown; re-solving replaces the
        entry in place (same key, same position in the walk)."""
        from selplot._inspect import verdict_of
        from ._image import Artifact
        said = verdict_of(w)
        for uname, val in (getattr(w, "values", None) or {}).items():
            key = f"{label}.{uname}"
            art = Artifact(key, val, origin=f"solve {label}"
                           + ("" if said == "converged" else f", {said}"))
            art.reads = (w,)
            self.artifacts[key] = art

    def sample(self, expr: str, **axes):
        """Evaluate an expression on a grid, in one call: the session-
        level "sample this on a grid" a research session reached for 600
        s.eval calls to get.

            ys = s.sample("rad(w1)(r)", r=np.linspace(0, 30, 601))
            Z  = s.sample("psi(vc, 2.0)(x, e)", x=xs, e=es)   # meshgrid, ij

        Axes are taken in keyword order; the result's shape is the axes'
        lengths.  Selections the expression depends on solve first, as
        eval does."""
        import jax
        import jax.numpy as jnp

        import sel.nodes  # noqa: F401  -- ensures sel is importable first
        from sel.parser import parse_expr

        if not axes:
            raise ValueError("sample needs at least one axis, e.g. "
                             "sample('f(x)', x=np.linspace(0, 1, 100))")
        # solve anything the expression reads, exactly as eval would
        mentioned = set(re.findall(r"[A-Za-z_]\w*", expr)) - set(axes)
        self._solve_for(mentioned)
        self._weights.settle(names_read(expr) - set(axes))
        import numpy as np
        p = self.program
        names = list(axes)
        node = parse_expr(f"\\{' '.join(names)}. ({expr})")
        f = p.ev.eval(node, p.scope)
        grids = [np.asarray(v, dtype=np.float64) for v in axes.values()]
        mesh = np.meshgrid(*grids, indexing="ij")
        shape = mesh[0].shape
        flat = [jnp.asarray(m.ravel()) for m in mesh]
        out = jax.vmap(
            lambda *a: jnp.asarray(p.ev.value(f.call(p.ev, a))))(*flat)
        out = np.asarray(out)
        return out.reshape(shape + out.shape[1:])

    @staticmethod
    def _warm_start(w) -> dict:
        import numpy as np
        start = {}
        for name, val in w.values.items():
            if hasattr(val, "coefficients"):       # BoundFn wrapper
                start[name] = np.asarray(val.coefficients)
            elif not callable(val):
                start[name] = np.asarray(val)
        return start

    def follow(self, target: str, name: str, values, expr: str | None = None,
               ref: str | None = None):
        """Warm continuation along a parameter (sellab review, moved to
        the top of the build order): redefine `name` to each value in
        turn, re-solve `target` seeded from the previous step's
        solution, and keep every witness. `name` must already be a
        defined constant or a bound data symbol -- the session's own
        invalidation does the bookkeeping, so dependents re-solve and
        nothing is served stale. The session is left at the LAST value.

        Returns a FollowResult; `expr`, if given, is evaluated after
        each solve. `ref` is a second expression evaluated there too: the
        curve the sweep is supposed to land on, usually a closed form in
        `name`."""
        import numpy as np
        if name not in self.data and ("def", name) not in self.blocks:
            raise ValueError(
                f"follow varies a defined constant or data symbol; "
                f"'{name}' is neither (define it first: {name} = ...)")
        if target not in self.selections():
            raise ValueError(f"'{target}' is not a selection")
        values = [float(v) for v in values]
        if ref is not None and values:
            self._check_reference(target, name, values[0], ref)
        rows = FollowResult(target=target, name=name, expr=expr, ref=ref)
        seed = None
        prev = self._witnesses.get(target)
        if prev is not None:
            seed = self._warm_start(prev)
        from selplot._inspect import standing
        for v in values:
            self._set_constant(name, v)
            w = self.run(target, start=seed)
            seed = self._warm_start(w)
            rows.values.append(v)
            rows.witnesses.append(w)
            rows.objectives.append(float(w.objective))
            stands = standing(w)                   # False on a stalled input too
            if expr is not None:
                rows.evals.append(
                    np.asarray(self.program.ev.value(self.eval(expr))))
                # after: reading it may have solved it
                rows.expr_reads.append([u for u in self.sources(names_read(expr)) if u is not w])
                if any(standing(u) is False for u in rows.expr_reads[-1]):
                    stands = False
            if ref is not None:
                rows.refs.append(self._reference(ref))
                rows.ref_reads.append([u for u in self.sources(names_read(ref)) if u is not w])
            rows.converged.append(stands)
        return rows

    def _set_constant(self, name: str, v: float):
        if name in self.data:
            self.set_data(name, v)
        else:
            self.define(f"{name} = {v!r}")

    def _reference(self, ref: str) -> float:
        import numpy as np
        at = np.asarray(self.program.ev.value(self.eval(ref)))
        if at.ndim:
            raise ValueError(f"the reference '{ref}' has shape {at.shape}; "
                             "a reference curve needs one number per step")
        return float(at)

    def _check_reference(self, target: str, name: str, v: float, ref: str):
        """Refuse a bad reference with the session as it was: it is read
        once at the first value, and everything that took is put back."""
        class Read(Exception):
            pass
        try:
            with self._all_or_nothing():
                self._set_constant(name, v)
                self._reference(ref)
                raise Read
        except Read:
            pass

    def refine(self, name: str, tol: float = 1e-4, levels: int = 2,
               **ladders):
        """Check basis and quadrature resolution by re-solving `name` on a
        finer discretization ladder via `sel.Program.refine`.

        When no explicit `ladders` are supplied, every Chebyshev-discretized
        function unknown on `name` grows ~1.5x per step (rounded to even
        counts, e.g. cheb(14, 12) -> cheb(22, 20)) and `quad` scales to at
        least `2 * max_degree + 6` so quadrature never starves the finer
        basis.
        """
        import dataclasses

        import sel.nodes as N

        p = self.program
        if name not in p.selections():
            known = ", ".join(p.selections()) or "none yet"
            raise ValueError(f"'{name}' is not a selection; there are: {known}")
        if levels < 2:
            raise ValueError("refine needs at least 2 levels")
        if self._weights.untrained_by(name):
            raise ValueError(f"'{name}' reads a network it does not train, and a refinement "
                             "solves in programs of its own, where that is untrained")

        via = None
        if not ladders:
            from sel.parser import parse, parse_expr
            from sel.printer import to_ascii
            basis = self._basis(name)
            if not basis:
                raise ValueError(
                    f"'{name}' has no Chebyshev-discretized function unknowns "
                    "to refine (pass an explicit data ladder from Python: "
                    f"s.refine('{name}', N=[...]))")
            disc_map = {u: sizes for u, (sizes, _) in basis.items()}
            stmt = self._strategy(name)
            if stmt is None:
                # sel picks the solver by the problem: ask it which
                stmt = parse(f"{name} via {self.run(name).method.split()[0]}")[0]
            cur_quad = next((int(p.ev.value(p.ev.eval(o.value, p.scope)))
                             for o in stmt.options if o.key == "quad"), None)
            # sel's refine grows what the via line names, so a basis sel
            # chose by itself is written out
            discs = tuple(N.Option("disc", u, parse_expr(f"cheb({', '.join(map(str, sizes))})"))
                          for u, (sizes, given) in basis.items() if not given)
            via = to_ascii([dataclasses.replace(stmt, options=stmt.options + discs)]
                           ).split(" via ", 1)[1]

            def _grow(d: int) -> int:
                step = max(4, ((d + 2) // 2 + 1) // 2 * 2)
                return d + step

            built: dict[str, list] = {u: [degs] for u, degs in disc_map.items()}
            for _ in range(levels - 1):
                for u in built:
                    prev_d = built[u][-1]
                    built[u].append(tuple(_grow(d) for d in prev_d))

            quads = []
            for lv in range(levels):
                max_d = max(max(built[u][lv]) for u in built)
                base_q = cur_quad if (lv == 0 and cur_quad is not None) else 0
                if lv == 0 and cur_quad is None:
                    base_q = max(24, 2 * max_d + 4)
                quads.append(max(base_q, 2 * max_d + 6) if lv > 0 else base_q)
            built["quad"] = quads
            ladders = {
                k: ([d[0] if isinstance(d, tuple) and len(d) == 1 else d for d in v])
                for k, v in built.items()
            }

        return self.program.refine(name, via=via, tol=tol, **ladders)

    def _from_source(self, call: str):
        """sel2rtl is given the program's text, where no fit has been run."""
        fn = call.partition("(")[0].strip()
        if self._weights.networks({fn}):
            raise ValueError(f"'{fn}' reads the weights of a network, which the "
                             "program's text does not hold")

    def fixed(self, call: str, fmt: str | tuple[int, int], *,
              bound: float = 0.05, register: str | None = None):
        """Compile and run a SEL function at fixed-point format `fmt` (e.g.
        'Q8.16') via sel2rtl (optional extra `sellab[rtl]`). Publishes scaled
        and aligned register traces into session data and artifacts."""
        from ._fixed import run_fixed
        self._from_source(call)
        return run_fixed(self, call, fmt, bound=bound, register=register)

    def fixed_sweep(self, call: str, fracs, *, int_bits: int = 8,
                    width: int | None = None, bound: float = 0.05,
                    register: str | None = None, metric: str = "stall",
                    ref: str | None = None):
        """Sweep fraction bits for a fixed-point build and collect stall
        clocks or errors across formats (requires `sellab[rtl]`)."""
        from ._fixed import sweep_fixed
        self._from_source(call)
        return sweep_fixed(self, call, fracs, int_bits=int_bits, width=width,
                           bound=bound, register=register, metric=metric, ref=ref)

    def _capture_where_regs(self, expr: str, fn_eval):
        """Run `fn_eval(p)` while capturing concrete `where` bindings of any
        evaluated Closure so recurrence registers (e.g. `y` in `rosen(d)`)
        become reachable by name and in `session.artifacts`."""
        import numpy as np
        from ._frozen import freeze
        from ._image import Artifact

        p = self.program
        ev = p.ev
        orig_let = ev.eval_Let
        orig_call = ev.eval_Call
        call_stack: list[str] = []
        captured: list[tuple[str, dict]] = []

        def _wrapped_call(node, env):
            cname = getattr(node.fn, "id", None) if hasattr(node, "fn") else None
            call_stack.append(cname or "")
            try:
                return orig_call(node, env)
            finally:
                call_stack.pop()

        def _wrapped_let(node, env):
            import jax
            env2 = env.child()
            ev.bind_defs(env2, node.defs)
            out = ev.eval(node.body, env2)
            # Only capture top-level closure where-blocks (not nested inside tracers)
            owner = call_stack[-1] if call_stack else ""
            if owner and len(call_stack) == 1:
                regs = {}
                for k in list(env2.vars):
                    try:
                        val = ev.lookup(env2, k)
                        raw = ev.value(val)
                        if isinstance(raw, jax.core.Tracer):
                            continue
                        arr = np.asarray(raw, dtype=np.float64)
                    except Exception:
                        continue
                    if arr.ndim >= 1:
                        regs[k] = arr
                if regs:
                    captured.append((owner, regs))
            return out

        ev.eval_Call = _wrapped_call
        ev.eval_Let = _wrapped_let
        try:
            res = fn_eval(p)
        finally:
            ev.eval_Call = orig_call
            ev.eval_Let = orig_let

        for owner, regs in captured:
            for rname, arr in regs.items():
                self._where_regs[rname] = (owner, arr)
                self.artifacts[f"{owner}.{rname}"] = Artifact(
                    f"{owner}.{rname}", arr, origin=f"eval {expr}")
                self.artifacts[f"{owner}.{rname}"].expr = expr
                self.artifacts[f"{owner}.{rname}"].reads = tuple(
                    self.sources(names_read(expr)))
                if rname not in p.globals.vars and rname not in self.data:
                    frozen = freeze(arr)
                    if frozen is not None:
                        p.scope.vars[rname] = frozen
                        p._published.add(rname)
        return res

    def registers(self, expr: str) -> dict:
        """Evaluate a recurrence call (e.g. 'rosen(d)') and return a dict of
        its captured `where` registers."""
        self.eval(expr)
        return {k: v for k, (_, v) in self._where_regs.items()}

    def eval(self, expr: str):
        self._weights.settle(names_read(expr))
        try:
            return self._capture_where_regs(expr, lambda p: p.eval(expr))
        except Exception:
            # an invalidated chain: if a selection publishes a name this
            # expression uses, solve it (fresh, in the current program)
            # and retry once -- never serve a stale value
            mentioned = set(re.findall(r"[A-Za-z_]\w*", expr))
            if not self._solve_for(mentioned):
                raise
            return self._capture_where_regs(expr, lambda p: p.eval(expr))
