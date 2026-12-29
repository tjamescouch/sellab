# selplot

three-stage plotting library that inspects a solved sel witness, produces a backend-free plot specification, and renders it with solver evidence visible.

## state

- `Subject`: chosen name, structural kind (`fun1`, `fun2`, `fun3`, `funN`, `array`, `matrix`, `paths`, `scalar`, `alone`, `deep`), source (`where` or `unknown`), program-derived domains, array shape, and vectorized evaluator or value
- `Evidence`: selection label, optimization direction (`argmin` or `argmax`), objective value, convergence state (`True`, `False`, or `None` for fixed-budget runs), constraint violation, solver method, and equation residuals
- `PlotSpec`, `Panel`, and `Layer`: plain data structures holding plot kind, sampled arrays, axis labels, evidence headline, non-convergence warning text, and layer styling options

## capabilities

- inspect a solved witness (`inspect`, `describe`) and select the default subject: first a derivative-free `where`-helper built directly on a function unknown in the selection's own `where` block, then the selection's first drawable unknown [partial: `where`-helpers attached to a separate helper definition outside the selection (`vortex`'s `res`) are out of the witness's scope and must be redefined in the session or via a top-level `picture` definition]
- map subject kinds to default plot specs (`spec`): 1D functions to lines, 2D functions to 3D surfaces, 3D functions to mid-plane heatmap slices, `[M, 2]` and `[K, T, 2]`/`[T, N, 2]` arrays to equal-aspect plane paths, vectors of length `<= 32` to bar charts, longer vectors to step lines, matrices to square-pixel heatmaps, single scalar unknowns with a problem object to 1D objective landscapes, and higher-arity functions or rank-3+ arrays to evidence text panels [partial: 4D+ functions (`funN`) and generic rank-3+ unknown arrays (`deep`) have no default 1D/2D `PlotSpec` and fall back to text panels unless walked via [artifacts](artifacts.md) or `:cloud`]
- compile any sel expression over 1 or 2 named domains (`sel_lambda`, `expr_spec`) into a single grid-vectorized callable evaluated in either a witness's local scope or a program's global scope
- compute five diagnostic `PlotSpec` views (`_views.py`), each carrying a plain-text finding in `extras["say"]`:
  - `landscape_spec`: 1D curve or 2D contour slice of the objective around the solved point (along explicit coordinates or the two softest curvature directions), pulling back onto equality constraints, shading infeasible regions, and marking any feasible point in the window strictly better than the witness [partial: min-max games and witnesses without a retained `problem` object cannot build a landscape]
  - `contour_spec`: labelled 2D isolines of any expression with optional gradient or custom 2-component vector-field arrows
  - `spectrum_spec`: sorted eigenvalues of a `via eigen` witness, Hessian curvature at a witness, or any matrix
  - `resid_spec` and `hist_spec`: residual or expression distribution histogram, ordered sequence with outlier markers and bias summary, and constraint slack
  - `cloud_spec`: 3D point clouds sampled from `f(x, y, z)^2` and colored by sign for one or more 3-variable solved functions
- draw multi-panel layered figures (`Panel`, `Layer`, `draw_figure`, `crossings`) supporting `curve`, `fill`, `path`, `path3`, `points`, `points3`, `bars`, `image`, `lines`, `stream`, `arrows`, `surface`, `floor`, and marching-edge `f = 0` zero-crossings in light and dark themes
- draw solver iterate trajectories across optimization steps [not-implemented: `sel` witnesses do not record intermediate solver iterate paths]

## interfaces

exposes:
- `selplot.inspect(witness)` / `selplot.describe(witness, subject=None)` - return `Description`
- `selplot.spec(witness, subject=None)` / `selplot.expr_spec(target, expr, **domains)` - return `PlotSpec`
- `selplot.sel_lambda(target, expr, *params)` - return grid-vectorized callable
- `selplot.landscape_spec(...)`, `contour_spec(...)`, `spectrum_spec(...)`, `resid_spec(...)`, `hist_spec(...)`, `cloud_spec(...)`
- `selplot.draw(plot_spec, cmap=None)` / `selplot.plot(target, subject=None, show=True, cmap=None, **domains)` - render and return a `Figure`

depends on:
- `sel` witnesses, programs, parser, and evaluator

## invariants

- `inspect`, `describe`, `spec`, `expr_spec`, and `*_spec` never import or invoke `matplotlib`
- function domains are read from the program's discretization (`ChebFn` / `ChebNFn`), never guessed from array shapes
- every witness-backed `PlotSpec` title includes the objective value, solver method, and convergence status (`converged`, `no convergence verdict (fixed budget)`, or `NOT CONVERGED`), plus non-zero constraint violation and worst equation residual RMS
- fixed-budget runs (`converged is None`) never display `converged` and never trigger the red `NOT CONVERGED` failure stamp reserved for `converged is False`
