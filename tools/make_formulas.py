"""The formula beside every example in the browser page, made from its sel.

    python tools/make_formulas.py path/to/sel      writes examples/viewer/formulas/

sel's own parser reads each program, and this prints the tree as TeX, one
line for each definition. Nothing is written by hand, so a formula cannot say
something its program does not. What is left out: `via` lines (how to solve,
not what) and definitions named `picture` (what to draw).

sel's rules that TeX has to spell out:
  - an index on the right of `z[i] = W[i, j] v[j]` that is not on the left is
    summed, term by term, so the sum is written;
  - a free index in a constraint means "for all";
  - `f >> g` is f first, so it is g after f;
  - `*` between arrays is entry by entry, `W x` is a product of matrices.

KaTeX turns the TeX into MathML, which browsers draw themselves. It is only
needed here (`npm install katex`, and NODE_PATH if it is elsewhere), never by
the page.
"""
from __future__ import annotations

import dataclasses
import json
import pathlib
import posixpath
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
VIEWER = ROOT / "examples" / "viewer"

GREEK = set("""alpha beta gamma delta epsilon zeta eta theta iota kappa mu nu xi pi rho sigma tau upsilon phi chi
psi omega Gamma Delta Theta Lambda Xi Pi Phi Psi Omega""".split()) | {"lam", "eps"}
SHORT = {"lam": "lambda", "eps": "varepsilon", "epsilon": "varepsilon"}
PLAIN_FN = {"sin", "cos", "tan", "sinh", "cosh", "tanh", "log"}
WORD_FN = set("""max min sum prod mean std var select abs sqrt exp mod floor clip clamp norm relu softmax logsumexp
sign atan2 xent map data text vocab windows train test corpus draw concat linspace len KL N dx dy lap div H""".split()) | PLAIN_FN
COMPARE = {"=": "=", "!=": r"\neq", "<": "<", "<=": r"\le", ">": ">", ">=": r"\ge"}
WIDE = 58                       # characters, roughly, before a sum is broken over lines
TALL = re.compile(r"\\(frac|sum|int|prod|begin|sqrt|underset|operatorname\*|left)")


def walk(x):
    if isinstance(x, tuple):
        for y in x:
            yield from walk(y)
    elif dataclasses.is_dataclass(x):
        yield x
        for f in dataclasses.fields(x):
            yield from walk(getattr(x, f.name))


def par(s, a="(", b=")"):
    return rf"\left{a}{s}\right{b}" if TALL.search(s) else f"{a}{s}{b}"


def width(s):
    """About how many characters wide the formula is, once set."""
    s = re.sub(r"\\(left|right|mathrm|operatorname\*?|mathbb|mathbf|text|quad|frac|sqrt|big)\b", "", s)
    s = re.sub(r"\\[A-Za-z]+", "x", s)
    return len(re.sub(r"[\\{}^_&\s]", "", s))


def deep(s):
    """How many fractions sit inside one another."""
    most, open_, stack = 0, 0, []
    for m in re.finditer(r"\\frac\{|\}\{|[{}]", s):
        t = m[0]
        if t == r"\frac{":
            stack.append("top")
            open_ += 1
        elif t == "}{" and stack and stack[-1] == "top":
            stack[-1] = "bottom"
        elif t == "}{":
            pass
        elif t == "{":
            stack.append("")
        elif stack and stack.pop() == "bottom":
            open_ -= 1
        most = max(most, open_)
    return most


REDUCE = {"sum", "mean", "std", "len", "logsumexp", "xent", "KL", "N"}


class Tex:
    """One program's printer. `N` is sel's nodes module, `P` its parser."""

    def __init__(self, tree, N, P, data=None):
        """`data`: how many indices each array the page loads for this program has."""
        self.N, self.P, self.tree = N, P, tree
        self.rank = dict(data or {})
        self.data = set(self.rank)
        self.level = {**P.BINARY, **P.LOGIC}
        self.top = {s.name for s in tree if hasattr(s, "name")}
        self.functions, self.tensors, self.scalars, self.all = set(), set(), set(), set()
        for x in walk(tuple(tree)):
            if isinstance(x, N.Name):
                self.all.add(x.id)
            if isinstance(x, N.Call) and isinstance(x.fn, N.Name):
                self.functions.add(x.fn.id)
            if isinstance(x, N.Index) and isinstance(x.base, N.Name):
                self.tensors.add(x.base.id)
            if isinstance(x, N.Deriv) and isinstance(x.expr, N.Name):
                self.functions.add(x.expr.id)
            if isinstance(x, (N.Decl, N.TypeDecl)):
                plain = isinstance(x, N.TypeDecl) and isinstance(x.type, N.TBase) and not x.type.shape
                (self.scalars if plain else self.tensors).add(x.name)
            if isinstance(x, N.Param):
                self.tensors.add(x.name)
            if isinstance(x, N.BindType):
                (self.functions if isinstance(x.type, N.TFun) else
                 self.scalars if isinstance(x.type, N.TBase) and not x.type.shape else self.tensors).add(x.name)
            if isinstance(x, N.BindIn):
                self.scalars.add(x.name)
            if isinstance(x, N.BindDraw) and x.tupled:      # a row of the data
                self.tensors |= set(x.names)
            if isinstance(x, N.Def):
                self.all.add(x.name)
                if x.params is not None or isinstance(x.body, N.Lambda) or (isinstance(x.body, N.BinOp) and x.body.op == ">>"):
                    self.functions.add(x.name)
                elif x.index is None and all(isinstance(y, (N.Num, N.BinOp, N.Neg)) for y in walk(x.body)):
                    self.scalars.add(x.name)
                elif x.index is not None or isinstance(x.body, N.Vec):
                    self.tensors.add(x.name)
            if isinstance(x, N.Module):
                self.functions.add(x.name)
        for x in walk(tuple(tree)):       # the most indices a name is ever given or used with
            name, k = None, 0
            if isinstance(x, N.Index) and isinstance(x.base, N.Name):
                name, k = x.base.id, len(x.args)
            elif isinstance(x, N.Def) and x.index is not None:
                name, k = x.name, len(x.index)
            elif isinstance(x, N.Decl):
                name, k = x.name, len(x.shape)
            elif isinstance(x, (N.TypeDecl, N.BindType)) and isinstance(x.type, (N.TBase, N.TShape)):
                name, k = x.name, len(x.type.shape or ())
            if name is not None:
                self.rank[name] = max(self.rank.get(name, 0), k)
        for n, k in (data or {}).items():
            (self.tensors if k else self.scalars).add(n)
        self.indexed = {x.base.id for x in walk(tuple(tree)) if isinstance(x, N.Index) and isinstance(x.base, N.Name)} | \
            {x.name for x in walk(tuple(tree)) if isinstance(x, N.Def) and x.index}
        self.bodies = {x.name: x for x in tree if isinstance(x, N.Def) and x.params is not None}
        self.scalars -= self.tensors
        self.defined = set()
        # what is made from arrays is an array
        self.made, self.params = set(), set()
        plain = [x for x in walk(tuple(tree)) if isinstance(x, N.Def) and x.params is None]
        before = None
        while before != (before := (len(self.made), sum(self.rank.values()))):
            for x in plain:
                if x.index is None and self.array(x.body):
                    self.made.add(x.name)
                elif x.index is not None and self.rank[x.name] == len(x.index) and self.array(x.body):
                    self.rank[x.name] += 1
        self.scalars -= self.tensors | self.made
        # what the program itself gives a meaning to, anywhere in it
        self.defined = set(self.top)
        for x in walk(tuple(tree)):
            self.defined |= {x.name} if isinstance(x, (N.Def, N.Decl, N.BindVar, N.BindType, N.BindIn, N.BindRel)) else set()
            self.defined |= set(getattr(x, "params", None) or ()) if isinstance(x, (N.Def, N.Module, N.Lambda)) else set()
            self.defined |= set(x.names) if isinstance(x, N.BindDraw) else set()
        made = {x.name for x in tree if isinstance(x, N.Module)}
        self.weighers = {x.name for x in tree if isinstance(x, N.Def) and isinstance(x.body, N.Binder) and x.body.kind == "soft"}
        for x in tree:                    # net = bigram(V): a network is a function
            if isinstance(x, N.Def) and isinstance(x.body, N.Call) and getattr(x.body.fn, "id", "") in made:
                self.functions.add(x.name)
        seen = {}
        for n in self.all | self.defined:
            t = self.nm(n)
            if seen.setdefault(t, n) != n:
                raise ValueError(f"{n} and {seen[t]} would both be written {t}")

    # ------------------------------------------------------------- names

    def name(self, s):
        sub = ""
        m = re.fullmatch(r"([A-Za-z]+?)_?(\d+)", s)
        # p0 is p with a subscript, unless the program also has p[0] or p
        if m and m[1] not in self.all and m[1] not in self.top and s not in self.indexed:
            s, sub = m[1], m[2]
        m = re.fullmatch(r"([A-Za-z]+)_(\w+)", s)
        if m and (len(m[1]) == 1 or m[1] in GREEK):        # lam_tv, V_0
            s, sub = m[1], r"\mathrm{" + m[2].replace("_", r"\_") + "}"
        if s == "inf":
            t = r"\infty"
        elif s in GREEK:
            t = "\\" + SHORT.get(s, s)
        elif len(s) == 1:
            t = s
        else:
            t = r"\mathrm{" + s.replace("_", r"\_") + "}"
        return t, sub

    def nm(self, s, extra=""):
        t, sub = self.name(s)
        subs = ",".join(x for x in (sub, extra) if x)
        return t + (f"_{{{subs}}}" if subs else "")

    @staticmethod
    def num(s):
        m = re.fullmatch(r"([\d.]+)[eE]([+-]?)(\d+)", s)
        if m:
            power = f"10^{{{'-' if m[2] == '-' else ''}{int(m[3])}}}"
            head = re.sub(r"\.0*$", "", m[1])
            return power if head == "1" else rf"{head}\times {power}"
        return re.sub(r"\.0*$", "", s)

    # ------------------------------------------------------- expressions

    def lv(self, e):
        N = self.N
        if isinstance(e, N.BinOp):
            if e.op == "-" and isinstance(e.left, N.Num) and float(e.left.text) == 0:
                return 60
            return self.level[e.op]
        if isinstance(e, N.Neg):
            return 60
        if isinstance(e, N.Not):
            return 34
        if isinstance(e, N.App):
            return 90 if self.is_fn(e.fn) else 70
        if isinstance(e, (N.Lambda, N.Binder)):
            return 5
        return 100

    def is_fn(self, e):
        N = self.N
        if isinstance(e, N.Name):
            return e.id in self.functions and e.id not in self.tensors and e.id not in self.scalars or (
                e.id in WORD_FN and e.id not in self.defined)
        return False

    def ex(self, e, least=0, more=False, cond=False):
        """`more`: something follows on the right that an open-ended form would seem to take in."""
        N = self.N
        if isinstance(e, (N.Lambda, N.Binder)):
            closed = isinstance(e, N.Binder) and e.kind in ("sum", "prod", "int", "E", "grad", "lse", "max", "min", "soft")
            if (more and not (closed and more == "+")) or least > (49 if closed else 0):
                return par(self.show(e))
            return self.show(e)
        if isinstance(e, N.BinOp) and e.op in COMPARE and not cond:
            return r"\mathbf{1}" + par(self.show(e, cond=True), "[", "]")
        if self.lv(e) < least:
            return par(self.show(e, cond=cond))
        return self.show(e, more, cond)

    def args(self, xs):
        return ",\\,".join(self.ex(x) for x in xs)

    def show(self, e, more=False, cond=False):
        N = self.N
        if isinstance(e, N.Name):
            return self.nm(e.id)
        if isinstance(e, N.Num):
            return self.num(e.text)
        if isinstance(e, N.Str):
            return r"\text{“" + e.value.replace("_", r"\_") + "”}"
        if isinstance(e, N.Param):
            return self.nm(e.name)
        if isinstance(e, N.Tup):
            return par(self.args(e.items))
        if isinstance(e, N.Vec):
            if e.items and all(isinstance(r, N.Vec) for r in e.items):
                rows = r" \\ ".join(" & ".join(self.ex(x) for x in r.items) for r in e.items)
                return r"\begin{bmatrix}" + rows + r"\end{bmatrix}"
            return par(self.args(e.items))
        if isinstance(e, N.Norm):
            return r"\left\lVert " + self.ex(e.expr) + r"\right\rVert" + (f"_{{{e.sub}}}" if e.sub else "")
        if isinstance(e, N.BinOp):
            return self.binop(e, more, cond)
        if isinstance(e, N.Neg):
            return "-" + self.ex(e.expr, 61, more)
        if isinstance(e, N.Not):
            return r"\neg " + self.ex(e.expr, 35, more, True)
        if isinstance(e, N.App):
            if self.is_fn(e.fn):
                return self.call(e.fn, (e.arg,))
            inner = e.fn.arg if isinstance(e.fn, N.App) and getattr(e.fn.fn, "id", "") == "log" else e.fn
            if isinstance(inner, N.Call) and getattr(inner.fn, "id", "") in self.weighers:
                # pi(W, c) a: the weight a softmin gives to a
                return ("" if inner is e.fn else r"\log\,") + self.ex(inner) + "_{" + self.ex(e.arg) + "}"
            return self.beside(self.ex(e.fn, 70, True), self.ex(e.arg, 71, more))
        if isinstance(e, N.Call):
            return self.call(e.fn, e.args)
        if isinstance(e, N.Index):
            return self.index(e)
        if isinstance(e, N.Deriv):
            return self.ex(e.expr, 90, True) + "'"
        if isinstance(e, N.Lambda):
            ps = ",".join(self.nm(p) for p in e.params)
            return (ps if len(e.params) == 1 else f"({ps})") + r"\mapsto " + self.ex(e.body)
        if isinstance(e, N.Binder):
            return self.binder(e)
        if isinstance(e, N.All):
            return r"\cdot"
        raise TypeError(f"no TeX for {e!r}")

    @staticmethod
    def beside(a, b, mark=r"\,"):
        return a + (r" \cdot " if re.match(r"[\d.]", b) and mark == r"\," else mark + " ") + b

    def index(self, e):
        N = self.N
        inner = ",".join(self.span(a) if isinstance(a, N.BinOp) and a.op == ".." else self.ex(a) for a in e.args)
        if isinstance(e.base, N.Name):
            return self.nm(e.base.id, inner)
        base = self.ex(e.base, 90, True)
        if isinstance(e.base, N.Index):       # p[a][b]: two subscripts, in turn
            return "{" + base + "}_{" + inner + "}"
        return base + "_{" + inner + "}"

    def span(self, r):
        return self.ex(r.left) + r"\,..\," + self.ex(r.right)

    def scalar(self, e):
        N = self.N
        if isinstance(e, N.Num):
            return True
        if isinstance(e, N.Name):
            return e.id in self.scalars
        if isinstance(e, N.BinOp):
            return self.scalar(e.left) and self.scalar(e.right)
        if isinstance(e, N.Neg):
            return self.scalar(e.expr)
        if isinstance(e, N.Index):
            return not self.array(e)
        if isinstance(e, (N.Norm,)):
            return True
        if isinstance(e, (N.Call, N.App)) and isinstance(getattr(e, "fn", None), N.Name) and e.fn.id in ("sqrt", "exp", "log", "sin", "cos"):
            return self.scalar(e.args[0] if isinstance(e, N.Call) else e.arg)
        return False

    def product(self, e):
        """W x, or a longer product with one in it."""
        N = self.N
        if isinstance(e, N.BinOp) and e.op == "*":
            return not (self.array(e.left) and self.array(e.right)) and (self.product(e.left) or self.product(e.right))
        return isinstance(e, N.App) and not self.is_fn(e.fn) and self.array(e.fn) and self.array(e.arg)

    def array(self, e):
        N = self.N
        if isinstance(e, N.Name):
            return e.id in self.tensors or e.id in self.made and e.id not in self.params
        if isinstance(e, N.BinOp):
            return self.array(e.left) or self.array(e.right)
        if isinstance(e, N.Neg):
            return self.array(e.expr)
        if isinstance(e, N.Binder) and e.kind == "grad":       # as many numbers as what it is taken in
            return any(self.array(N.Name(b.name)) for b in e.binds)
        if isinstance(e, N.Index):        # U[t] of a U[t, i, j] is still an array
            return any(isinstance(a, N.All) or (isinstance(a, N.BinOp) and a.op == "..") for a in e.args) or (
                isinstance(e.base, N.Name) and self.rank.get(e.base.id, 0) > len(e.args))
        if isinstance(e, N.App) and not self.is_fn(e.fn):      # W x
            return self.array(e.fn) or self.array(e.arg)
        if isinstance(e, (N.Call, N.App)) and isinstance(e.fn, N.Name):
            args, f = (e.args if isinstance(e, N.Call) else (e.arg,)), e.fn.id
            d = self.bodies.get(f)
            if d is not None and d.index:
                return True
            if f in self.defined and (d is None or d.where):
                return False
            if f in REDUCE or not any(self.array(a) for a in args):
                return False
            if d is None:
                return True
            saved = self.tensors
            self.tensors = saved | {p for p, a in zip(d.params, args) if self.array(a)}
            try:
                return self.array(d.body)
            finally:
                self.tensors = saved
        return isinstance(e, N.Vec)

    def binop(self, e, more, cond):
        N, op, lv = self.N, e.op, self.level[e.op]
        if op == "/":
            top, bottom = self.ex(e.left), self.ex(e.right)
            if deep(top) > 1:                     # fractions this far down are too small to read
                return r"\frac{1}{" + bottom + r"}\, " + par(top)
            return r"\frac{" + top + "}{" + bottom + "}"
        if op == "^":
            base = self.ex(e.left, 81, True)
            simple = isinstance(e.left, (N.Name, N.Param, N.Index, N.Num, N.Norm)) or base.startswith(("(", r"\left("))
            f = e.left.fn if isinstance(e.left, (N.Call, N.App)) else None
            if f is not None and isinstance(f, N.Name) and self.is_fn(f):
                simple = f.id not in ("exp", "sqrt", "select") or f.id in self.top
            if isinstance(e.left, N.Deriv) or not simple:
                base = base if base.startswith((r"\left(", "(")) and not isinstance(e.left, N.Deriv) else par(base)
            return base + "^{" + self.ex(e.right) + "}"
        if op == "**":
            return par(self.ex(e.left)) + r"^{\circ " + self.ex(e.right) + "}"
        if op == ">>":
            return self.ex(e.right, lv + 1, True) + r" \circ " + self.ex(e.left, lv, True)
        if op == "..":
            return self.span(e)
        if op in COMPARE:
            return self.ex(e.left, lv + 1, "+") + f" {COMPARE[op]} " + self.ex(e.right, lv + 1, more)
        if op in ("and", "or"):
            return self.ex(e.left, lv, True, True) + (r" \land " if op == "and" else r" \lor ") + self.ex(e.right, lv + 1, more, True)
        if op == "-" and isinstance(e.left, N.Num) and float(e.left.text) == 0:
            return "-" + self.ex(e.right, 60, more)
        if op in "+-":
            right = self.ex(e.right, lv + 1, more)
            if right.startswith("-"):
                right = f"({right})"
            return self.ex(e.left, lv, "+") + f" {op} " + right
        if op == "*":
            for one, other in ((e.left, e.right), (e.right, e.left)):
                if isinstance(one, N.Num) and float(one.text) == 1:      # (a < b) * 1.0
                    return self.ex(other, lv, more)
            mark = r"\,"
            left, right = self.ex(e.left, lv, True), self.ex(e.right, lv + 1, more)
            if self.array(e.left) and self.array(e.right):
                mark = r" \odot"
                if self.product(e.left):          # u o (W x), not u o W x
                    left = par(left)
                if self.product(e.right):
                    right = par(right)
            return self.beside(left, f"({right})" if right.startswith("-") else right, mark)
        if op == ".":
            return self.ex(e.left, lv, True) + r" \cdot " + self.ex(e.right, lv + 1, more)
        raise TypeError(f"no TeX for the operator {op}")

    def call(self, fn, args):
        N = self.N
        f = fn.id if isinstance(fn, N.Name) and fn.id not in self.top and (fn.id not in self.local) else None
        a = args
        if f == "sqrt":
            return r"\sqrt{" + self.ex(a[0]) + "}"
        if f == "exp":
            s = self.ex(a[0])
            return f"e^{{{s}}}" if width(s) < 26 and not TALL.search(s.replace(r"\frac", "", 1)) else r"\exp" + par(s)
        if f == "abs":
            return par(self.ex(a[0]), "|", "|")
        if f == "floor":
            return r"\left\lfloor " + self.ex(a[0]) + r"\right\rfloor"
        if f in PLAIN_FN or f in ("max", "min"):
            return "\\" + f + par(self.args(a))
        if f == "select":
            c = self.ex(a[0], 0, False, True)
            if not (isinstance(a[0], N.BinOp) and a[0].op in COMPARE):
                c += r" \neq 0"
            return (r"\begin{cases}" + self.ex(a[1]) + r" & \text{if } " + c + r" \\ " + self.ex(a[2]) +
                    r" & \text{otherwise}\end{cases}")
        if f == "KL":
            return r"D_{\mathrm{KL}}\left(" + self.ex(a[0]) + r"\,\Vert\," + self.ex(a[1]) + r"\right)"
        if f == "N":
            return r"\mathcal{N}" + par(self.args(a))
        if f in ("dx", "dy", "lap", "div") and len(a) == 1:
            sign = {"dx": r"\partial_x ", "dy": r"\partial_y ", "lap": r"\nabla^2 ", "div": r"\nabla\!\cdot "}[f]
            return sign + self.ex(a[0], 90, True)
        if f in WORD_FN:
            return r"\operatorname{" + f + "}" + par(self.args(a))
        head = self.ex(fn, 90, True)
        if isinstance(fn, N.Call) and isinstance(fn.fn, N.Name) and fn.fn.id in ("dx", "dy", "lap", "div") and fn.fn.id not in self.top:
            head = par(head)
        return head + par(self.args(a))

    # ----------------------------------------------------------- binders

    def shape(self, xs):
        if len(xs) == 1:
            return self.ex(xs[0])
        return r" \times ".join(self.ex(x, 61) for x in xs)

    def type_(self, t):
        N = self.N
        if isinstance(t, N.TBase):
            return rf"\mathbb{{{t.name}}}" + (f"^{{{self.shape(t.shape)}}}" if t.shape else "")
        if isinstance(t, N.TShape):
            return rf"\mathbb{{R}}^{{{self.shape(t.shape)}}}"
        if isinstance(t, N.TTuple):
            parts = [self.type_(x) for x in t.items]
            return rf"{parts[0]}^{{{len(parts)}}}" if len(set(parts)) == 1 and "^" not in parts[0] else r" \times ".join(parts)
        if isinstance(t, N.TFun):
            return self.type_(t.arg) + r" \to " + self.type_(t.res)
        if N.is_range(t):
            return f"[{self.ex(t.left)},\\,{self.ex(t.right)}]"
        raise TypeError(f"no TeX for the type {t!r}")

    def bind(self, b):
        N = self.N
        if isinstance(b, N.BindVar):
            return self.nm(b.name)
        if isinstance(b, N.BindType):
            return self.nm(b.name) + (r"\colon " if isinstance(b.type, N.TFun) else r" \in ") + self.type_(b.type)
        if isinstance(b, N.BindIn):
            if isinstance(b.domain, N.BinOp) and b.domain.op == "..":
                return self.nm(b.name) + "=" + self.span(b.domain)
            return self.nm(b.name) + r" \in " + self.ex(b.domain)
        if isinstance(b, N.BindRel):
            return self.nm(b.name) + (r" \in " + self.type_(b.type) + r",\ " + self.nm(b.name) if b.type is not None else "") + \
                f" {COMPARE[b.op]} " + self.ex(b.expr)
        if isinstance(b, N.BindDraw):
            names = ",".join(self.nm(n) for n in b.names)
            return (f"({names})" if b.tupled else names) + r" \sim " + self.ex(b.dist)
        raise TypeError(f"no TeX for the binder {b!r}")

    def binds(self, bs):
        """w: R, b: R is one membership: w, b in R."""
        N, out = self.N, []
        for b in bs:
            t = self.type_(b.type) if isinstance(b, N.BindType) and not isinstance(b.type, N.TFun) else None
            if t and out and out[-1][1] == t:
                out[-1][0].append(self.nm(b.name))
            else:
                out.append(([self.nm(b.name) if t else self.bind(b)], t))
        rows = [",".join(n) + (rf" \in {t}" if t else "") for n, t in out]
        if len(rows) > 1 and width("".join(rows)) > 16:
            return r"\substack{" + r" \\ ".join(rows) + "}"
        return r",\ ".join(rows)

    def chosen(self, e):
        """A selection: an argmin or argmax, or a min or max over unknowns."""
        N = self.N
        return isinstance(e, N.Binder) and (e.kind in ("argmin", "argmax") or e.kind in ("min", "max") and (
            bool(e.constraints) or any(isinstance(b, (N.BindType, N.BindRel)) for b in e.binds)))

    def head(self, e):
        N = self.N
        names = {"argmin": r"\operatorname*{arg\,min}", "argmax": r"\operatorname*{arg\,max}", "min": r"\min", "max": r"\max"}
        if e.bare:
            unknown = list(dict.fromkeys(x.name for x in walk(e.body) if isinstance(x, N.Param)))
            return names[e.kind] + "_{" + (",".join(self.nm(u) for u in unknown) or r"\text{weights}") + r"}\ "
        return names[e.kind] + "_{" + self.binds(e.binds) + r"}\ "

    def binder(self, e):
        N, k = self.N, e.kind
        if self.chosen(e):
            s = self.head(e) + self.ex(e.body)
            if e.constraints:
                s += r"\ \text{ s.t. }\ " + r",\ \ ".join(self.constraint(c) for c in e.constraints)
            return s
        additive = isinstance(e.body, N.BinOp) and self.level[e.body.op] <= 50
        if e.constraints:
            raise TypeError(f"no TeX for constraints on {k}")
        body = self.ex(e.body, 51 if additive else 0)
        if body.startswith("-"):
            body = f"({body})"
        if k == "int":
            signs, tails = "", ""
            for b in e.binds:
                signs += rf"\int_{{{self.ex(b.domain.left)}}}^{{{self.ex(b.domain.right)}}}"
                tails = r"\,d" + self.nm(b.name) + tails
            return signs + " " + body + tails
        if k in ("sum", "prod"):
            signs = ""
            for b in e.binds:
                if isinstance(b, N.BindIn) and isinstance(b.domain, N.BinOp) and b.domain.op == "..":
                    signs += rf"\{k}_{{{self.nm(b.name)}={self.ex(b.domain.left)}}}^{{{self.ex(b.domain.right)}}}"
                else:
                    signs += rf"\{k}_{{{self.bind(b)}}}"
            return signs + " " + body
        inside = self.binds(e.binds)
        if k == "grad":
            return rf"\nabla_{{\!{inside}}} " + body
        if k == "E":
            return rf"\mathop{{\mathbb{{E}}}}_{{{inside}}} " + body
        if k == "soft":
            return r"\operatorname*{softmin}_{" + inside + ("" if e.temp is None else r";\ " + self.ex(e.temp)) + r"}\ " + body
        if k in ("max", "min"):
            return rf"\{k}_{{{inside}}} " + body
        raise TypeError(f"no TeX for the binder {k}")

    def constraint(self, c):
        s = self.ex(c, 0, False, True)
        free = self.free(c)
        return s + (r"\ \ \forall " + ",".join(self.nm(f) for f in free) if free else "")

    # -------------------------------------------------------- statements

    def free(self, e):
        """Index names in `e` that nothing defines (sel's index_names)."""
        N, names, bound = self.N, [], set()
        for x in walk(e):
            if isinstance(x, N.Index):
                names += [a.id for a in x.args if isinstance(a, N.Name)]
            elif isinstance(x, N.Binder):
                for b in x.binds:
                    bound |= set(getattr(b, "names", ())) | {getattr(b, "name", None)}
            elif isinstance(x, N.Lambda):
                bound |= set(x.params)
        return [n for n in dict.fromkeys(names) if n not in bound and n not in self.known]

    def summed(self, body):
        """The sums sel leaves unwritten, written: each term over its free indices."""
        N = self.N
        if isinstance(body, N.BinOp) and body.op in "+-":
            return N.BinOp(body.op, self.summed(body.left), self.summed(body.right))
        free = sorted(self.free(body))
        return N.Binder("sum", tuple(N.BindVar(f) for f in free), body) if free else body

    def lhs(self, d):
        N = self.N
        inner, ranges = [], []
        for i in d.index or ():
            inner.append(self.nm(i.name) if isinstance(i, N.BindIn) else self.ex(i))
            if isinstance(i, N.BindIn):
                ranges.append(self.bind(i))
        s = self.nm(d.name, ",".join(inner))
        if d.params is not None:
            s += par(",\\,".join(self.nm(p) for p in d.params))
        return s, ranges

    def broken(self, e, room):
        """An expression as lines: broken at the terms of a sum, or of the
        sum inside an integral, where it is too wide for one."""
        N = self.N
        whole = self.ex(e)
        if width(whole) <= room:
            return [whole]
        if isinstance(e, N.Lambda):
            inner = self.broken(e.body, room)
            return [self.ex(dataclasses.replace(e, body=N.Name("BODY"))).replace(r"\mathrm{BODY}", "") + inner[0]] + \
                [r"\quad " + x for x in inner[1:]]
        if isinstance(e, N.BinOp) and e.op in "+-":
            out = []
            for k, line in enumerate(self.pieces(e)):
                out.append(line)
            first = e
            while isinstance(first, N.BinOp) and first.op in "+-" and self.lv(first) < 60:
                first = first.left
            if isinstance(first, N.Binder) and width(out[0]) > room and out[0].startswith(self.ex(first, 50, "+")):
                lead = self.broken(first, room)
                rest = out[0][len(self.ex(first, 50, "+")):].strip()
                out = lead + ([rest] if rest else []) + out[1:]
            return out
        if isinstance(e, N.Binder) and e.kind in ("int", "sum", "E") and isinstance(e.body, N.BinOp) and e.body.op in "+-":
            parts = self.pieces(e.body)
            mark = N.Name("BODY")
            before, after = self.ex(dataclasses.replace(e, body=mark)).split(r"\mathrm{BODY}")
            if len(parts) > 1:
                return [before + r"\big( " + parts[0]] + [r"\quad " + p for p in parts[1:-1]] + [r"\quad " + parts[-1] + r"\big)" + after]
        if isinstance(e, N.BinOp) and e.op == "*" and isinstance(e.right, N.BinOp) and e.right.op in "+-":
            parts = self.pieces(e.right)
            if len(parts) > 1:
                return [self.ex(e.left, self.lv(e), True) + r"\, \big( " + parts[0]] + [r"\quad " + p for p in parts[1:-1]] + \
                    [r"\quad " + parts[-1] + r"\big)"]
        return [whole]

    def pieces(self, e):
        """The terms of a long sum, for one to a line."""
        N, out = self.N, []

        def go(x):
            if isinstance(x, N.BinOp) and x.op in "+-" and not (isinstance(x.left, N.Num) and float(x.left.text) == 0):
                go(x.left)
                r = self.ex(x.right, 51)
                out.append(f"{x.op} " + (f"({r})" if r.startswith("-") else r))
            else:
                out.append(self.ex(x, 50, "+"))
        go(e)
        lines = [out[0]]
        for t in out[1:]:
            if width(lines[-1]) + width(t) > WIDE:
                lines.append(t)
            else:
                lines[-1] += " " + t
        return lines

    def lines(self, d, first="", known=()):
        """A definition's lines: (left, right) pairs for an aligned block."""
        N = self.N
        outer = self.known, self.local, self.params
        params = set(d.params or ())
        where = {w.name for w in d.where}
        mine = {i.name if isinstance(i, N.BindIn) else i.id for i in d.index or () if isinstance(i, (N.BindIn, N.Name))}
        self.known = self.known | params | where | mine
        self.local = self.local | params | where
        self.params = (self.params | params) - where
        left, ranges = self.lhs(d)
        body, rows = d.body, []
        if d.index:
            body = self.summed(body)
        if self.chosen(body):
            self.known |= {n for b in body.binds for n in (getattr(b, "names", None) or (b.name,))}
            head, inner = self.head(body), body.body
            parts = self.broken(inner, WIDE - width(head))
            rows = [("", head + parts[0])] + [("", r"\qquad " + p) for p in parts[1:]]
            for k, c in enumerate(body.constraints):
                rows.append(("", (r"\text{s.t. }\ " if k == 0 else r"\phantom{\text{s.t. }}\ ") + self.constraint(c)))
        else:
            rows = [("", p if k == 0 else r"\quad " + p) for k, p in enumerate(self.broken(body, WIDE))]
        rows[0] = (left, "= " + rows[0][1])
        rows[1:] = [(a, r"\quad " + b) for a, b in rows[1:]]
        if ranges:
            rows[-1] = (rows[-1][0], rows[-1][1] + r"\qquad (" + r",\ ".join(ranges) + ")")
        for k, w in enumerate(d.where):
            inner = self.lines(w)
            for j, (a, b) in enumerate(inner):
                mark = (r"\text{where }\ " if k == 0 else r"\phantom{\text{where }}\ ") if j == 0 else r"\phantom{\text{where }}\quad "
                rows.append(("", r"\quad " + mark + a + b))
        self.known, self.local, self.params = outer
        return rows

    def module(self, s):
        N = self.N
        d = N.Def(s.name, s.params, None, s.body, s.where)
        saved = self.known
        self.known = self.known | {x.name for x in s.decls}
        rows = self.lines(d)
        self.known = saved
        each = [self.nm(x.name) + r" \in \mathbb{R}^{" + self.shape(x.shape) + "}" for x in s.decls]
        for k in range(0, len(each), 4):
            mark = r"\text{weights }\ " if k == 0 else r"\phantom{\text{weights }}\ "
            rows.append(("", r"\quad " + mark + r",\ ".join(each[k:k + 4])))
        return rows

    def blocks(self):
        """[(is a selection, rows)] for the statements that say what is computed."""
        N, out = self.N, []
        self.known, self.local = set(self.top) | self.data | set(self.unknowns()), set()
        for s in self.tree:
            if isinstance(s, N.TypeDecl):
                out.append((False, [(self.nm(s.name), r"\in " + self.type_(s.type))]))
            elif isinstance(s, N.Module):
                out.append((False, self.module(s)))
            elif isinstance(s, N.Def):
                chosen = self.chosen(s.body)
                if re.match(r"picture(_|$)", s.name) and not chosen:
                    continue
                out.append((chosen or any(self.chosen(x) for x in walk(s.body)), self.lines(s)))
            elif not isinstance(s, N.Strategy):
                raise TypeError(f"no TeX for the statement {s!r}")
        return out

    def unknowns(self):
        """A solved selection's unknowns are names the rest of the program can read."""
        N = self.N
        for s in self.tree:
            if isinstance(s, N.Def) and self.chosen(s.body):
                for b in s.body.binds:
                    if len(getattr(b, "name", "")) > 1 or not isinstance(b, N.BindVar):
                        yield b.name


def loaded(example):
    """How many indices each array has that the page loads for an example."""
    if not example.get("data"):
        return {}
    listed = json.loads((VIEWER / example["data"] / "index.json").read_text())["entries"]
    return {e["key"][5:]: len(e["shape"]) for e in listed if e["key"].startswith("data.") and "shape" in e}


def formulas(source, sel_nodes, sel_parser, data=None):
    """[what is selected, everything else] as TeX, "" for a part that is empty."""
    blocks = Tex(sel_parser.parse(source), sel_nodes, sel_parser, data).blocks()
    out = []
    for chosen in (True, False):
        rows = [f"{a} &{b}" for c, block in blocks if c == chosen for a, b in block]
        out.append(r"\begin{aligned}" + r" \\ ".join(rows) + r"\end{aligned}" if rows else "")
    return out


def program_of(example):
    """Where an example's program is in the sel repository."""
    return posixpath.normpath(example["program"].split("/main/", 1)[1])


def main(sel_repo):
    from sel import nodes, parser
    examples = json.loads((VIEWER / "examples.json").read_text())
    out = {}
    for e in examples:
        source = (pathlib.Path(sel_repo) / program_of(e)).read_text()
        tex = formulas(source, nodes, parser, loaded(e))
        out[e["name"]] = {"program": source.rstrip(), "tex": tex}
    js = """const katex = require('katex');
      const all = JSON.parse(require('fs').readFileSync(0, 'utf8'));
      const one = (t) => katex.renderToString(t, { output: 'mathml', displayMode: true, throwOnError: true, strict: false })
        .replace(/^<span class="katex">/, '').replace(/<\\/span>$/, '').replace(/<annotation[\\s\\S]*?<\\/annotation>/, '')
        // letters that browsers no longer restyle, as the letters themselves
        .replace(/<(mi|mn) mathvariant="double-struck">([RZBE])<\\/\\1>/g, (_, t, c) => `<mi>${{ R: 'ℝ', Z: 'ℤ', B: '𝔹', E: '𝔼' }[c]}</mi>`)
        .replace(/<mn mathvariant="bold">1<\\/mn>/g, '<mn>𝟏</mn>')
        .replace(/<mi mathvariant="script">N<\\/mi>/g, '<mi>𝒩</mi>');
      for (const n of Object.keys(all)) all[n].math = all[n].tex.map((t) => t && one(t));
      process.stdout.write(JSON.stringify(all));"""
    done = subprocess.run(["node", "-e", js], input=json.dumps(out), capture_output=True, text=True)
    if done.returncode:
        sys.exit(done.stderr)
    folder = VIEWER / "formulas"
    folder.mkdir(exist_ok=True)
    for old in folder.glob("*.json"):
        old.unlink()
    for name, f in json.loads(done.stdout).items():
        (folder / f"{name}.json").write_text(json.dumps(f, ensure_ascii=False, indent=0) + "\n")
    print(f"{len(out)} formulas in {folder}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "../sel")
