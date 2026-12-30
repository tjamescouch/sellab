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

- hold that rule on every route to a figure
- a solve that reads another solve's answer, directly, through definitions or through `:data` taken from it, says so when that one is not plainly converged (`converged, but reads bad (NOT CONVERGED)`); when it stalled, the figure carries the `NOT CONVERGED` warning and a sweep counts the point as not converged
- data bound from an artifact keeps the verdict of the solve it came from
- a network keeps the verdict of the solve that trained the weights it holds now; an untrained one has none
- a sweep's `plot` expression that reads another, stalled solve makes the point not converged; a `ref` that reads one is named in the title and warned about on the figure
- a name an expression binds itself (index, parameter, `where` name, unknown such as `?w`) is not a read; what a range or `'[w]` takes from outside is
- never count a fixed-budget run as converged or as failed
- label fixed-budget runs (`converged is None`) as `no convergence verdict (fixed budget)`, never as `converged`
- label `converged is True` runs carrying solver `caveats` as `converged but NOT certified` alongside the caveat text, at the prompt and on the figure
- read function domains directly from the program's Chebyshev discretization or integral binders, never by guessing from array shapes
- evaluate multi-dimensional fields on coordinate grids in one vectorized call rather than point-by-point Python loops
- default re-solves to cold starts; warm starting requires explicit `:warm`, `start=...`, or `:follow` continuation
- enable persistent XLA compilation caching (`~/.cache/sel/xla`) when `JAX_COMPILATION_CACHE_*` environment variables are unset
