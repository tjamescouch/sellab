# follow-and-refine

sweeps a parameter with warm continuation (`:follow`) and checks Chebyshev basis and quadrature convergence (`:refine`).

## flow

1. on `:follow <target> <name> = <range> [plot <expr>] [ref <expr>]`, [repl](../components/repl.md) parses linear, log-spaced, or explicit values (11 when no count is given) and calls `Session.follow`.
2. [session](../components/session.md) verifies `<name>` is a defined constant or bound data entry and `<target>` is a selection, seeding step 0 from `<target>`'s cached witness when present.
3. at each sweep value, [session](../components/session.md) updates `<name>`, invalidates `<target>` and downstream dependents, solves `Session.run(target, start=seed)`, and passes the new witness forward as the next `seed`.
4. [repl](../components/repl.md) prints converged, caveated, failed, and fixed-budget step counts (plus worst gap vs. `ref` when supplied) and plots the curve with filled markers for converged points, open red circles for non-converged points, grey squares for fixed-budget points, and an interior-minimum star.
5. on `:refine [<target>] [<tol>]`, [session](../components/session.md) builds its finer ladder of degrees and `quad`, delegates to `sel.Program.refine`, and prints per-level objectives, moves, and the `resolved` / `NOT resolved` verdict.

## failure modes

- unknown sweep symbol or non-selection target: raises `ValueError` before mutating session state.
- non-positive log-sweep bounds: rejects the sweep with `ValueError` [partial: the prompt prints `log spacing needs positive endpoints` and raises nothing].
- non-scalar `ref`: rejects the sweep with `ValueError` before mutating session state [partial: noticed only after the first value has been solved, so `<name>` is left at that value].
- non-converged continuation step: retains the stalled witness, marks `converged[i] = False`, prints the solver reason, and plots an open red circle with a title warning.
- target has no Chebyshev function unknowns on `:refine`: raises `ValueError` explaining how to pass explicit array/data ladders from Python [partial: it is still refused, but with `module 'sel.nodes' has no attribute 'TArrow'`].
