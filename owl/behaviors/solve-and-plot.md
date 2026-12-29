# solve-and-plot

defining or modifying sel statements in a session, solving a selection on reference, and rendering an evidence-stamped figure.

## flow

1. the user feeds sel definitions (`area = @[...] ...`), strategy lines (`area via ...`), `:load`, `:data`, `:use`, or `:start` commands into [repl](../components/repl.md).
2. [session](../components/session.md) splits and keys each statement (`def`, `via`, `decl`), stores or replaces it in `blocks` at its original position, and invalidates any cached witnesses or captured `where`-registers that textually or transitively depend on the changed name or its published unknowns.
3. the user enters a selection's bare name (or an expression or view command that reads it).
4. [session](../components/session.md) builds or reuses `sel.Program` (republishing surviving witnesses as `FrozenFn` snapshots and carrying intact module weights), solves any uncached prerequisite selections in definition order, projects or evaluates any `:start` / `:warm` seed, and calls `program.run(name, start=seed)`.
5. [session](../components/session.md) caches the returned witness, records each solved unknown in [artifacts](../components/artifacts.md) as `<label>.<unknown>`, stores warm-start coefficients, and drains any `:start` fallback notices from `session.notes` through [repl](../components/repl.md).
6. if the session defines a non-selection `picture` statement, [repl](../components/repl.md) evaluates and plots `picture` (pairing `picture_x` and `-- xaxis:` when present) wrapped with the witness's evidence line; otherwise [selplot](../components/selplot.md) runs `inspect` -> `spec` -> `draw`.
7. if `w.converged is False`, [repl](../components/repl.md) prints `!! NOT CONVERGED` with the solver's reason and stamps a red warning across the figure; if `w.converged is True` with `w.caveats`, [repl](../components/repl.md) prints `!! converged but NOT certified` with the caveats.

## failure modes

- **incomplete or invalid sel syntax**: if a line is an unfinished block, [repl](../components/repl.md) buffers it at a `...` continuation prompt until an empty line or valid parse; if a finalized statement fails to parse, `Session.try_define` rolls back the block so prior definitions and cached witnesses remain intact.
- **failed or incompatible `:start` iterate**: `Session.set_start` records the error in `_failed_starts` (or drops a Chebyshev projection that no longer matches a changed `disc` line), runs the next solve from the default start, and prints an explicit notice at solve time.
- **broken `picture` definition**: [repl](../components/repl.md) prints `picture failed: <reason> -- default plot` and falls back to `selplot.plot(w)` rather than hiding the error or showing nothing.
- **non-converged solver run**: the witness is still cached and drawn so the stalled iterate can be inspected (or retried with `:warm`), and the figure is visibly stamped `NOT CONVERGED -- a stalled iterate, not a solution`.
- **undrawable higher-dimensional unknown**: when a witness holds only 4D+ functions or rank-3+ arrays without a `picture` definition, [selplot](../components/selplot.md) renders a text panel carrying the solver evidence instead of raising an exception.
