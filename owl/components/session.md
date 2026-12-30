# session

incremental `.sel` program manager supporting in-place redefinition, transitive witness caching and invalidation, warm continuation sweeps, and discretization refinement.

## state

- ordered statement map preserving definition positions across replacements (`def`, `via`, `decl`)
- bound data map (`data`), base directory (`base_dir`), optional `.sel.yaml` sidecar path, warm-start toggle (`warm`), user `:start` expressions, and pending user-facing warning `notes`
- live `sel.Program` instance, cached witnesses, surviving `FrozenFn` Chebyshev closures, trained module weights, captured `where` recurrence registers, fixed-point run records, and ordered [artifacts](artifacts.md)

## capabilities

- define or replace top-level `.sel` definitions, indexed families, shape declarations, `via` strategies, and standalone `where` blocks (`define`, `try_define`), rolling back cleanly on parse errors without losing cached witnesses [partial: `define` stores the text unparsed and never rolls back; for `try_define`, see the invariants]
- load `.sel` files atomically (`load`): one bad line restores the source, order, base directory, and sidecar; resolves relative dataset paths beside the first loaded file and auto-loads `<first>.sel.yaml`
- bind non-shadowing definitions directly into the active `sel.Program`, or rebuild cleanly while preserving unaffected function witnesses as store-independent `FrozenFn` closures and carrying trained module weights forward
- invalidate cached witnesses and captured `where` registers transitively whenever an upstream definition, published unknown (including inline `?w` parameters), `via` line, `:start` seed, or `:data` tensor changes
- solve selections lazily on `run(name, start=None)`, solving uncached prerequisites in definition order and retrying uncertified witnesses from their last iterate when `warm` is enabled
- project `:start` expressions onto Chebyshev bases for 1D and 2D function unknowns or evaluate tensor/scalar starts directly, appending explicit fallback notices to `session.notes` when a start fails or drops on re-discretization [partial: `:start` Chebyshev projection covers 1D and 2D function unknowns only; 3D+ function starts raise `ValueError` and must be written on the `via` line]
- evaluate arbitrary `.sel` expressions (`eval`, `registers`) and vectorized N-D coordinate grids (`sample`), capturing closure `where` recurrence arrays into session scope and [artifacts](artifacts.md)
- sweep a constant or data binding (`follow`) with warm continuation from each step's witness to the next, leaving the session at the last value and recording per-step witnesses, objectives, optional `expr` values, and optional scalar `ref` benchmarks
- test Chebyshev basis and quadrature convergence (`refine`) over 2 levels by default: each size in `cheb(...)` grows by half, in an even step of at least 4 (8 to 14, 16 to 26, 34 to 52), with `quad >= 2 * max_degree + 6`; `resolved` means the last level moved the objective by less than `tol = 1e-4`, relative to `1 + |objective|` [partial: automatic ladders need a `disc` clause on the `via` line, so a function unknown on `sel`'s default basis is not refined; array/data refinement requires passing explicit keyword ladders from Python]

## interfaces

exposes:
- `Session(data=None, config=None)`
- `s.define(block)`, `s.try_define(block)`, `s.load(path)`, `s.set_data(name, value)`, `s.use(name)`, `s.load_traces(path)`, `s.set_start(name, expr)`
- `s.run(name, start=None)`, `s.eval(expr)`, `s.sample(expr, **axes)`, `s.registers(expr)`
- `s.follow(target, name, values, expr=None, ref=None)` -> `FollowResult`
- `s.refine(name, tol=1e-4, levels=2, **ladders)`
- `s.fixed(...)`, `s.fixed_sweep(...)` (delegated to [data-and-fixed](data-and-fixed.md))

depends on:
- `sel.Program`, parser, and Chebyshev function primitives
- [selplot](selplot.md), [artifacts](artifacts.md), and [data-and-fixed](data-and-fixed.md)

## invariants

- replacing a `(kind, name)` statement preserves its original position in program order
- parse errors never mutate existing definitions or invalidate cached witnesses [partial: a failed replacement restores the text but drops the witnesses that depend on it, in `try_define` and `load` alike; a failed block of several statements drops its first statement and keeps the rest, the broken one included]
- `eval` and `run` never read stale upstream definitions or invalidated prerequisite witnesses
- `FrozenFn` snapshots evaluate Chebyshev coefficients directly without reading a rebuilt `sel.Program`'s uninitialized parameter store
