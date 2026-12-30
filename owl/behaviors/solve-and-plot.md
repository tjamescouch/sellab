# solve-and-plot

defines or edits `.sel` statements in a session, solves a selection, and renders an evidence-stamped figure.

## flow

1. user feeds `.sel` definitions, `via` lines, `:load`, `:data`, `:use`, or `:start` commands into [repl](../components/repl.md).
2. [session](../components/session.md) keys each statement (`def`, `via`, `decl`), stores or replaces it in place, and transitively invalidates cached witnesses and `where` registers depending on the modified symbol or its unknowns.
3. user enters a selection's name (or an expression or diagnostic view reading it).
4. [session](../components/session.md) reuses or rebuilds `sel.Program` (preserving unaffected `FrozenFn` closures and module weights), solves uncached prerequisites in definition order, projects any `:start` / `:warm` seed, and invokes `program.run(name, start=seed)`.
5. [session](../components/session.md) caches the witness, registers `<label>.<unknown>` entries in [artifacts](../components/artifacts.md), and drains `session.notes` through [repl](../components/repl.md).
6. when a non-selection `picture` statement exists, [repl](../components/repl.md) evaluates and plots `picture` (with `picture_x` and `-- xaxis:` if defined) stamped with witness evidence; otherwise [selplot](../components/selplot.md) runs `inspect` -> `spec` -> `draw`.
7. [repl](../components/repl.md) stamps `NOT CONVERGED` in red across figures with `w.converged is False` and prints `converged but NOT certified` with caveats whenever `w.caveats` is non-empty.

## failure modes

- incomplete or invalid `.sel` syntax: unfinished blocks buffer at `...`; syntax errors on finalized blocks roll back cleanly without invalidating existing cached witnesses [partial: see the invariants of [session](../components/session.md)].
- incompatible `:start` expression: records the failure note, runs from the default start, and prints the fallback notice at solve time.
- runtime error in `picture`: prints `picture failed: <reason> -- default plot` and falls back to `selplot.plot(w)`.
- stalled solver (`converged is False`): caches and draws the iterate for inspection or `:warm` retry while stamping `NOT CONVERGED -- a stalled iterate, not a solution` [partial: default plots and diagnostic views say `this picture is not a solution`].
- 4D+ function or rank-3+ unknown without `picture`: renders an evidence text panel instead of raising an exception.
