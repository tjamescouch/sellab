# constraints

global stack, language-boundary, and numerical-honesty rules for sellab and selplot.

## stack

- python 3.10+ (`selection-calculus>=1.4`, `numpy`, `matplotlib`; transitive `jax` via `selection-calculus`)
- optional extras: `sellab[data]` (`pandas`, `pillow`) and `sellab[rtl]` (`sel2rtl`)
- browser gallery (`examples/viewer/`): static HTML, vanilla ES modules, HTML5 Canvas, and prebuilt `sel2metal` WebAssembly / WebGPU binaries (zero npm runtime dependencies)

## language and dependency boundaries

> never extend or alter sel's grammar; `sellab` and `selplot` operate strictly over standard `sel` syntax and `sel.Program` / witness objects.

- keep `selplot`'s inspection and specification stages (`_inspect.py`, `_spec.py`, `_views.py`) free of `matplotlib` imports so subject selection, domain reading, and numerical diagnostics remain testable as plain data
- never import `sel2rtl` at module import time or inside `_traces.py`; import `sel2rtl.slice` lazily only inside `_fixed.py` when `:fixed`, `Session.fixed`, or `Session.fixed_sweep` is invoked
- keep presentation inside `.sel` programs via standard `picture` (and optional `picture_x` / `-- xaxis:`) definitions rather than external per-example plot configuration files

## evidence and numerical honesty

> every witness plot must state the objective value, solver method, and convergence status in its title, and any solve with `converged is False` must carry an unmissable `NOT CONVERGED` warning on the figure itself.

- report fixed-budget runs (`converged is None`) as `no convergence verdict (fixed budget)`, never as `converged`
- surface `converged is True` runs carrying solver `caveats` as `converged but NOT certified` with the caveat text
- read function domains from the program's discretization (`ChebFn` / `ChebNFn` or integral binders), never by guessing from array shapes
- evaluate multi-dimensional fields on grids via vectorized `grid=True` / `jax.vmap` (`sel_lambda`, `Session.sample`), never via point-by-point Python loops over the runtime
- default re-solves to cold starts so results do not silently depend on history; warm starting requires explicit `:warm` opt-in, `start=...`, or `:follow` continuation
- enable JAX's persistent compilation cache by default (`~/.cache/sel/xla`) while respecting any user-set `JAX_COMPILATION_CACHE_*` environment variables
