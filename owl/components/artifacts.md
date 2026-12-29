# artifacts

rank-polymorphic tensor collection, medical/scientific imaging viewer, side-by-side comparator, and binary walk exporter for session data and solved unknowns.

## state

- `Artifact`: key (`data.<name>`, `<selection>.<unknown>`, `<fn>.<where_reg>`, or `<fn>@Qm.f.<reg>`), raw object, provenance string (`origin`), cyclic axis rotation index (`rot`), optional volume through-plane cut index (`cut`), and lazily materialized `float64` array (`value`) with domain axis metadata (`axes`)

## capabilities

- materialize solved Chebyshev functions (`ChebFn`, `ChebNFn` of arity 1–3) lazily on their own domains (`601`, `161x161`, or `49x49x49` grids) so stepping inspects the function graph rather than raw spectral coefficients (falling back to labeled Chebyshev coefficients for arity > 3)
- render any `Artifact` polymorphically by rank (`image`):
  - rank 0 (scalar): formatted text line (`None` figure)
  - rank 1 (vector): 1D line plot over domain coordinates or array index
  - rank 2 (matrix): heatmap with square pixels for index arrays, domain extents for sampled 2D functions, shared `:wl` clipping, and `:cmap` styling
  - rank 3+ (volume / higher tensor): 3-panel orthogonal central-slice multiplanar reformat (MPR) of the last three axes at central leading indices, or single-slice view when `art.cut` is set
- cycle axis permutations via `:rotate` (transposing 2D matrices or changing the through-plane axis of rank-3+ volumes) and step through volume slices via `:slice [i|+|-|off]` [partial: terminal `:slice` scrolls only the active through-plane axis (requiring `:rotate` to switch axes, whereas the browser viewer provides independent sliders on all three MPR cuts), and oblique arbitrary-angle MPR cuts are not implemented]
- compare two 1D curves or two 2D matrices of matching shape (`compare`, `:compare a ; b`) in one figure with shared grey/axis scaling beside their difference `a - b` on a zero-centered scale, printing max absolute and RMS differences [partial: rank-3+ volumes are rejected directly by `compare` and must be compared slice-by-slice via indexing such as `vol[k]`]
- export a session's `picture` (with `picture_x` and `xlabel`) and artifact walk (`export_walk`) as little-endian binary files (`float32` for 1D/2D decimated to `4096`/`512` per side; `uint8` quantized against recorded `lo`/`hi` for rank-3+ volumes decimated to `64` per side) plus an `index.json` manifest capped by entry count and byte budget

## interfaces

exposes:
- `Artifact(name, raw, origin="")`, `image(art, cmap=None, wl=None)`, `compare(a, b, names=("a", "b"), cmap=None, wl=None)`
- `export_walk(repl, out_dir, cap=40, budget=8<<20)` -> `index` dict

depends on:
- `numpy` and `matplotlib` (for `image` and `compare`; `export_walk` uses `numpy` and `json` only)

## invariants

- re-solving a selection updates its `<label>.<unknown>` artifact in place, preserving walk order
- when `:wl center width` is active, all 2D heatmaps, 3D MPR panels, and 2D `:compare` panels clip to `[center - width/2, center + width/2]` instead of per-image autoscaling
- `export_walk` records `"of": full_shape` in `index.json` whenever an array is strided down to its per-axis cap so consumers never mistake a decimated grid for full tensor resolution
