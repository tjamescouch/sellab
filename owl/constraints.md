# constraints

stack, language-boundary, and numerical-honesty rules for `sellab` and `selplot`.

## stack

- Python 3.10+ (`selection-calculus>=1.4`, `numpy`, `matplotlib`; transitive `jax` via `selection-calculus`)
- optional extras: `sellab[data]` (`pandas`, `pillow`) and `sellab[rtl]` (`sel2rtl`)
- browser viewer (`examples/viewer/`): static HTML, vanilla ES modules, HTML5 Canvas, and prebuilt `sel2metal` WebAssembly / WebGPU binaries (zero npm runtime dependencies)

## language and dependency boundaries

> Never extend or alter `sel`'s grammar; `sellab` and `selplot` operate strictly over standard `.sel` syntax and `sel.Program` / `Witness` values.

- keep `selplot`'s inspection, plot-spec, and diagnostic stages free of `matplotlib` imports so subject selection, domain reading, and diagnostics run and test as plain data
- import `sel2rtl.slice` lazily only when `:fixed`, `Session.fixed`, or `Session.fixed_sweep` executes; never import `sel2rtl` at startup or when reading `*_traces.npz`
- express per-example presentation inside `.sel` programs via standard `picture` (and optional `picture_x` / `-- xaxis:`) definitions rather than external plot config files

## evidence and numerical honesty

> Every witness plot states the objective value, solver method, and convergence status in its title, and any solve with `converged is False` carries an explicit `NOT CONVERGED` warning on the figure itself.

- hold that rule on every route to a figure [partial: `:hold` axes, from `:plot` or `:follow`, and `:plot u` for a function published by an earlier solve show neither evidence nor warning]
- never count a fixed-budget run as converged or as failed [partial: `:add follow` titles a sweep of 3 fixed-budget solves `3 of 3 converged`, and an artifact from a fixed-budget solve has the origin `solve fit, NOT converged`]
- label fixed-budget runs (`converged is None`) as `no convergence verdict (fixed budget)`, never as `converged`
- label `converged is True` runs carrying solver `caveats` as `converged but NOT certified` alongside the caveat text, at the prompt and on the figure [partial: the prompt says it, but the figure's title says only `converged`]
- read function domains directly from the program's Chebyshev discretization or integral binders, never by guessing from array shapes
- evaluate multi-dimensional fields on coordinate grids in one vectorized call rather than point-by-point Python loops
- default re-solves to cold starts; warm starting requires explicit `:warm`, `start=...`, or `:follow` continuation
- enable persistent XLA compilation caching (`~/.cache/sel/xla`) when `JAX_COMPILATION_CACHE_*` environment variables are unset
