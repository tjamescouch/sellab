# artifacts

rank-polymorphic tensor collection, scientific/medical slice viewer, side-by-side comparator, and binary walk exporter for session inputs and solved unknowns.

## state

- `Artifact`: key (`data.<name>`, `<selection>.<unknown>`, `<fn>.<where_reg>`, or `<fn>@Qm.f.<reg>`), raw object, provenance string (`origin`), cyclic axis rotation (`rot`), optional volume slice index (`cut`) with the axis (`plane`) or direction (`normal`) it counts along, and lazily sampled `float64` `value` with domain `axes`

## capabilities

- sample 1D–3D Chebyshev functions lazily on their declared domains (`601`, `161x161`, or `49x49x49` grids) so artifact walks display function values rather than raw spectral coefficients (falling back to labeled coefficients above 3D)
- render any `Artifact` polymorphically by rank (`image`): formatted text for rank-0 scalars, domain/index line plots for rank-1 vectors, square-pixel or domain-extent heatmaps for rank-2 matrices, and 3-panel orthogonal central-slice multiplanar reformats (MPR) or single-cut slices for rank-3+ volumes
- cycle axis permutations via `:rotate` and scrub volume slices via `:slice [i|+|-|off]`, across any axis (`:slice axis 0|1|2 [i|+|-]`) or any direction (`:slice across a,b,c [d|+|-]`: an oblique plane `d` voxels from the centre, linearly interpolated, blank outside the volume; along an axis it is exactly that axis's slice, counted from the middle one, `n // 2`); `axis 0|1|2` are the last three axes as `:rotate` left them, and every slice names both the axes it shows and where they stand in an array of higher rank
- compare two matching-shape 1D vectors, 2D matrices, or rank-3+ volumes (`compare`, `:compare a ; b`) on shared scaling beside a zero-centered `a - b` difference panel, printing max absolute and RMS differences; volumes are drawn at the slice that holds their largest difference, and the numbers are over all of both; entries that are not finite on one side and different on the other are counted and said (`NOT the same: 2 of 12 entries ...`), never left to read as equal; a side that is only `h.w` is the unknown w of the solve h, and an evidence line says so (`h.w: w of the solve h`), while in an expression a dot is sel's contraction and `h.w` is h times w
- export a session's `picture` and artifact walk (`export_walk`) as little-endian binary files (`float32` decimated to `4096`/`512` per side for 1D/2D; `uint8` quantized with `lo`/`hi` bounds and decimated to `64` per side for rank-3+ volumes) plus an `index.json` manifest, within 40 artifacts and 8 MiB, counting what was left out, the `picture` too, as `truncated` and naming what could not be evaluated in an entry with `error`; a `picture` read from a solve names it with its verdict in its `origin` (`program, from bad (NOT CONVERGED)`), as a value sent by `:serve` does

## interfaces

exposes:
- `Artifact(name, raw, origin="")`, `image(art, cmap=None, wl=None)`, `compare(a, b, names=("a", "b"), cmap=None, wl=None)`
- `export_walk(repl, out_dir, cap=40, budget=8<<20)` -> `index` dict

depends on:
- `numpy` and `matplotlib` (`export_walk` requires `numpy` and `json` only)

## invariants

- the tensors of a solve or register that a change has let go stay in the walk with `out of date` in their `origin`, on the served page and in an export too; `:data`, `:compare`, `:hist` and `:spectrum` solve again before they read one, or refuse
- re-solving a selection updates `<label>.<unknown>` in place without reordering the artifact walk
- active `:wl center width` bounds clip all 2D heatmaps, 3D MPR panels, and 2D `:compare` panels to `[center - width/2, center + width/2]`
- `export_walk` marks every non-finite entry so a reader can tell it from data: `float32` files keep NaN and infinity, a `uint8` volume that needs it gives up byte 255 (`nonfinite`) and spreads `lo`/`hi` over 0 to 254 (`levels`), and a scalar is written as `"NaN"`, `"Infinity"`, or `"-Infinity"`
- `export_walk` records `"of": full_shape` in `index.json` whenever an array is strided down to its per-axis cap
