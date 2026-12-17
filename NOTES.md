# Implementation notes

Findings from probing sel at HEAD (2026-12-16), so describe/plot build
on verified API, not on hope. Each line was exercised in a live session.

## What a witness exposes

- `w.values` — dict of the selection's unknowns only (`{"v": ...}`);
  where-helpers are not in it.
- `w.fn(name)` — evaluates ANY name visible to the selection over the
  solved unknown, where-helpers included: for soapfilm-shaped programs
  `w.fn("u")` is the surface the gallery draws. This is the subject
  lookup for describe. Signature `(name, grid=False)`.
- `w["v"]` — a BoundFn wrapping the solved function; `.fn` is the
  inner ChebFn with `.a`, `.b` (1D domain) and `.slot`; coefficients at
  `.coefficients`. 2D unknowns wrap ChebNFn with `.domains`.
- Evidence fields: `w.objective`, `w.converged`, `w.violation`,
  `w.method`, `w.iterations`, `w.grad_norm`, `w.label`, `w.kind`
  (argmin/argmax), `w.note` / `w.reason` on failure.
- `p.selections()` — names of the program's selections.
- `p.eval("any sel expression")` — evaluates with published solutions
  visible: the expression-plot path (`g(r) / r`). One parse+eval per
  call; fine for a few hundred samples, revisit if slow.
- `p.fn(name)` — program-scope names only (not where-helpers).

## Subject choice (confirmed shape)

Where-helpers built on the unknown are not published and not in
w.values, but w.fn reaches them. So describe's order stands: a
where-function on the unknown without derivatives first, then the
unknown itself. The where-defs' names come from the selection's AST
(p.stmts), not from the witness.

## The st chaining fix

sellab's session model (later lines see earlier solutions) depends on
sel >= the commit fixing free_names: published solutions are values
inside `st`, never for-all variables. Regression tests live in sel's
tests/test_schrodinger.py.
