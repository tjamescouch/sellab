# follow-and-refine

sweeping a parameter with warm continuation (`:follow`) and checking discretization and quadrature resolution (`:refine`).

## flow

1. for `:follow <target> <name> = <range> [plot <expr>] [ref <expr>]`, [repl](../components/repl.md) parses linear, log-spaced, or explicit list values and invokes `Session.follow`.
2. [session](../components/session.md) verifies `<name>` is an existing defined constant or bound data symbol and `<target>` is a selection, seeding the first step from `<target>`'s cached witness if one exists.
3. for each value in the sweep, [session](../components/session.md) updates `<name>` (via `set_data` or `define`), transitively invalidating `<target>` and any dependent selections, and calls `Session.run(target, start=seed)`.
4. each step's witness becomes the warm `seed` for the next step; [session](../components/session.md) records the witness, objective, convergence state, optional `expr` evaluation, and optional scalar `ref` evaluation, leaving the session at the final swept value.
5. [repl](../components/repl.md) prints counts of converged, uncertified, failed, and fixed-budget steps (grouping solver reasons for any failed or caveated values), reports the largest gap against `ref` when given, and plots the curve with filled markers for converged steps, open red circles for non-converged steps, grey squares for fixed-budget steps, and an annotated star at an interior minimum (or overlays onto held axes when `:hold on` is active).
6. for `:refine [<target>] [<tol>]`, [session](../components/session.md) inspects `<target>`'s Chebyshev `disc` degrees (or `sel`'s default function degrees), constructs a ~1.5x finer basis ladder with `quad >= 2 * max_degree + 6`, delegates to `sel.Program.refine(target, tol=tol, **ladders)`, and [repl](../components/repl.md) prints per-level objectives, moves, and the `resolved` / `NOT resolved` verdict.

## failure modes

- **unknown sweep parameter or target**: `Session.follow` raises `ValueError` before mutating session state if `<name>` is neither defined nor bound in `data`, or if `<target>` is not a selection.
- **non-positive log-sweep bounds or non-scalar `ref`**: [repl](../components/repl.md) rejects log sweeps with endpoints `<= 0`, and `Session.follow` raises `ValueError` if `ref` evaluates to a non-scalar array.
- **non-converged intermediate continuation step**: `Session.follow` keeps the step's witness, marks `converged[i] = False`, prints the solver note (`!! not converged at <name> = ...`), renders the point as an open red circle, and warns in the figure title (or omits non-converged points with a warning banner inside `:add follow`).
- **no Chebyshev unknowns on `:refine`**: `Session.refine` raises `ValueError` explaining that automatic ladders cover Chebyshev-discretized function unknowns and showing how to pass explicit data ladders from Python.
