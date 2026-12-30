# selplot

three-stage plotting library that inspects a solved `sel` witness, constructs a backend-free plot specification, and draws it with solver evidence visible.

## state

- `Subject`: selected name, structural kind (`fun1`, `fun2`, `fun3`, `funN`, `array`, `matrix`, `paths`, `scalar`, `alone`, `deep`), source (`where` or `unknown`), program-derived domains, shape, and vectorized evaluator or tensor value
- `Evidence`: selection label, direction (`argmin` or `argmax`), objective value, convergence verdict (`True`, `False`, or `None`), constraint violation, solver method, and equation residuals
- `PlotSpec`, `Panel`, and `Layer`: plain data records carrying plot kind, sampled arrays, axis labels, evidence headline, non-convergence warning text, and layer styles

## capabilities

- inspect a solved witness (`inspect`, `describe`) and pick the default subject: first a derivative-free `where`-helper over a function unknown in the selection's own `where` block, then the first drawable unknown [partial: `where`-helpers defined on an outer helper outside the selection lie outside the witness's local scope and require a top-level `picture` definition]
- map subject kinds to default plot specs (`spec`): 1D functions to lines (257 samples), 2D functions to 3D surfaces (61x61), 3D functions to slices at the third variable's midpoint (61x61), `[M, 2]` and `[K, T, 2]`/`[T, N, 2]` arrays to equal-aspect plane trajectories, vectors `<= 32` to bar charts, longer vectors to step lines, matrices to square-pixel heatmaps, single scalar unknowns to 1D objective slices, and higher-arity unknowns to evidence text panels [partial: 4D+ functions and generic rank-3+ unknown arrays fall back to evidence text panels unless walked via [artifacts](artifacts.md) or `:cloud`]
- compile any `.sel` expression over 1 or 2 named domains (`sel_lambda`, `expr_spec`) into a single grid-vectorized callable, sampled at 257 points or 121x121 unless `n` is given
- compute five diagnostic `PlotSpec` views, each recording a plain-text finding in `extras["say"]`:
  - `landscape_spec`: 1D curve or 2D contour slice around the solved point along named coordinates or the two softest curvature directions, pulling back onto equality constraints, shading infeasible regions, and flagging any feasible point in the window better than the answer by more than `1e-6 * (1 + |objective|)`; the window defaults to `1.5 * max(1, largest |coordinate|)` either side, over 241 points or 61x61, and a better point narrower than that spacing can be missed [partial: min-max games and witnesses without a retained problem bundle cannot build a landscape]
  - `contour_spec`: labelled 2D isolines with optional gradient or custom 2D vector-field arrows
  - `spectrum_spec`: sorted eigenvalues: the 12 lowest levels of a `via eigen` witness (12 highest for `argmax`), a witness's curvature within its constraints, where any negative value is named a saddle, or a matrix expression (singular values unless symmetric)
  - `resid_spec` and `hist_spec`: residual or expression histogram, ordered sequence with outliers beyond 3 interquartile ranges of the quartiles marked, a residual mean more than 4 standard errors off zero reported as bias, and constraint slack, tight within `1e-4`
  - `cloud_spec`: sign-colored 3D clouds of 16000 points per function, drawn from `f(x, y, z)^2` on a 72x72x72 grid with a fixed seed, across one or more 3D solved functions
- render multi-panel layered figures (`Panel`, `Layer`, `draw_figure`, `crossings`) across `curve`, `fill`, `path`, `path3`, `points`, `points3`, `bars`, `image`, `lines`, `stream`, `arrows`, `surface`, `floor`, and marching-edge `f = 0` zero-crossings in light and dark themes
- plot intermediate solver iterate trajectories across optimization steps [not-implemented: `sel` witnesses do not retain intermediate iterate histories]

## interfaces

exposes:
- `selplot.inspect(witness)` / `selplot.describe(witness, subject=None)` -> `Description`
- `selplot.spec(witness, subject=None)` / `selplot.expr_spec(target, expr, **domains)` -> `PlotSpec`
- `selplot.sel_lambda(target, expr, *params)` -> grid-vectorized callable
- `selplot.landscape_spec(...)`, `contour_spec(...)`, `spectrum_spec(...)`, `resid_spec(...)`, `hist_spec(...)`, `cloud_spec(...)`
- `selplot.draw(plot_spec, cmap=None)` / `selplot.plot(target, subject=None, show=True, cmap=None, **domains)` -> `Figure`

depends on:
- `sel` witnesses, programs, parser, and evaluator

## invariants

- `inspect`, `describe`, `spec`, `expr_spec`, and `*_spec` never import `matplotlib`
- function domains come exclusively from the program's discretization or integral binders, never guessed from array lengths
- every witness-backed `PlotSpec` title includes objective value, solver method, and convergence status, plus non-zero constraint violation and worst residual RMS
- fixed-budget runs (`converged is None`) never display `converged` and never trigger the red `NOT CONVERGED` failure banner reserved for `converged is False`
