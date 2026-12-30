# artifacts

rank-polymorphic tensor collection, scientific/medical slice viewer, side-by-side comparator, and binary walk exporter for session inputs and solved unknowns.

## state

- `Artifact`: key (`data.<name>`, `<selection>.<unknown>`, `<fn>.<where_reg>`, or `<fn>@Qm.f.<reg>`), raw object, provenance string (`origin`), cyclic axis rotation (`rot`), optional volume slice index (`cut`), and lazily sampled `float64` `value` with domain `axes`

## capabilities

- sample 1D–3D Chebyshev functions lazily on their declared domains (`601`, `161x161`, or `49x49x49` grids) so artifact walks display function values rather than raw spectral coefficients (falling back to labeled coefficients above 3D)
- render any `Artifact` polymorphically by rank (`image`): formatted text for rank-0 scalars, domain/index line plots for rank-1 vectors, square-pixel or domain-extent heatmaps for rank-2 matrices, and 3-panel orthogonal central-slice multiplanar reformats (MPR) or single-cut slices for rank-3+ volumes
- cycle axis permutations via `:rotate` and scrub volume slices via `:slice [i|+|-|off]` [partial: terminal `:slice` scrubs only the active through-plane axis (requiring `:rotate` to switch planes), and arbitrary-angle oblique MPR cuts are not implemented]
- compare two matching-shape 1D vectors or 2D matrices (`compare`, `:compare a ; b`) on shared scaling beside a zero-centered `a - b` difference panel, printing max absolute and RMS differences [partial: rank-3+ volumes must be indexed to 2D slices before calling `compare`]
- export a session's `picture` and artifact walk (`export_walk`) as little-endian binary files (`float32` decimated to `4096`/`512` per side for 1D/2D; `uint8` quantized with `lo`/`hi` bounds and decimated to `64` per side for rank-3+ volumes) plus an `index.json` manifest, stopping after 40 artifacts or once 8 MiB are written; the last entry may pass 8 MiB, `picture` is written whole, and `index.json` counts what was left out as `truncated`

## interfaces

exposes:
- `Artifact(name, raw, origin="")`, `image(art, cmap=None, wl=None)`, `compare(a, b, names=("a", "b"), cmap=None, wl=None)`
- `export_walk(repl, out_dir, cap=40, budget=8<<20)` -> `index` dict

depends on:
- `numpy` and `matplotlib` (`export_walk` requires `numpy` and `json` only)

## invariants

- re-solving a selection updates `<label>.<unknown>` in place without reordering the artifact walk
- active `:wl center width` bounds clip all 2D heatmaps, 3D MPR panels, and 2D `:compare` panels to `[center - width/2, center + width/2]`
- `export_walk` marks every non-finite entry so a reader can tell it from data [partial: 1D and 2D `float32` files keep NaN; `uint8` volumes write it as an ordinary level]
- `export_walk` records `"of": full_shape` in `index.json` whenever an array is strided down to its per-axis cap
