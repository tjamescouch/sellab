# session

incremental sel program manager that supports in-place redefinition, transitive witness caching and invalidation, warm continuation sweeps, and discretization refinement.

## state

- ordered statement map `blocks[(kind, name)]` (`def`, `via`, `decl`) preserving original definition order across replacements
- bound data dictionary (`data`), base directory (`base_dir`), optional `.sel.yaml` config path, warm-start flag (`warm`), user starting iterates and source expressions (`_user_starts`, `_start_exprs`), and loud failure notes (`notes`)
- live `sel.Program` instance, cached witnesses (`_witnesses`), trained module weight slots, captured recurrence `where`-registers (`_where_regs`), fixed-point runs (`_fixed_runs`), and ordered [artifacts](artifacts.md) dictionary

## capabilities

- define or replace top-level sel definitions, indexed families (`V[k: 1..K]` vs. scalar `V`), shape declarations, `via` strategies, and standalone `where` attachments (`define`, `try_define`), rolling back cleanly on parse errors without losing cached witnesses
- load `.sel` files atomically (`load`), resolving relative file loaders beside the first loaded file and picking up companion `.sel.yaml` sidecars
- bind live new definitions directly into an existing `sel.Program` when they do not shadow existing names or data, and otherwise rebuild the program while snapshotting surviving function witnesses as store-independent `FrozenFn` closures (`_frozen.py`) and carrying trained network weights across rebuilds
- invalidate cached witnesses and captured `where`-registers transitively whenever a depended-on definition, published unknown (including inline `?w` unknowns), `via` strategy, `:start` seed, or `:data` binding changes
- solve selections lazily on `run(name, start=None)`, automatically solving uncached prerequisite selections first, re-selecting shared unknown names (`_make_current`), and retrying uncertified witnesses from their last iterate when `warm` is enabled
- project user `:start` expressions onto Chebyshev bases for 1D and 2D function unknowns (reading degrees from `disc` and domains breadth-first from `int[...]` binders) or evaluate array/scalar starts directly, recording loud notes in `session.notes` whenever a start fails or drops on re-discretization [partial: `:start` Chebyshev projection supports 1D and 2D function unknowns only; 3D+ function starts raise `ValueError` and must be written on the `via` line]
- evaluate arbitrary sel expressions (`eval`, `registers`) with automatic prerequisite solving and capture top-level closure `where` recurrence arrays into session scope and [artifacts](artifacts.md)
- evaluate any sel expression across N-D coordinate grids in one vectorized call (`sample`)
- sweep a defined constant or bound data symbol (`follow`) with warm continuation from each step's witness to the next, recording per-step witnesses, objectives, optional `expr` evaluations, and optional scalar `ref` reference values
- verify Chebyshev basis and quadrature resolution (`refine`) by growing function unknown degrees ~1.5x per level and scaling `quad >= 2 * max_degree + 6` via `sel.Program.refine` [partial: automatic ladder generation covers Chebyshev-discretized function unknowns only; array/data refinement requires passing explicit keyword ladders from Python]

## interfaces

exposes:
- `Session(data=None, config=None)`
- `s.define(block)`, `s.try_define(block)`, `s.load(path)`, `s.set_data(name, value)`, `s.use(name)`, `s.load_traces(path)`, `s.set_start(name, expr)`
- `s.run(name, start=None)`, `s.eval(expr)`, `s.sample(expr, **axes)`, `s.registers(expr)`
- `s.follow(target, name, values, expr=None, ref=None)` -> `FollowResult`
- `s.refine(name, tol=1e-4, levels=2, **ladders)`
- `s.fixed(...)`, `s.fixed_sweep(...)` (delegated to [data-and-fixed](data-and-fixed.md))

depends on:
- `sel.Program`, parser, and Chebyshev `Fn` primitives
- [selplot](selplot.md) `sel_lambda`, [artifacts](artifacts.md) `Artifact`, and [data-and-fixed](data-and-fixed.md)

## invariants

- at most one block exists per `(kind, key)` in `blocks`, and replacing a block preserves its index in `order`
- defining or failing to parse a statement never corrupts previously cached witnesses of unaffected selections
- `eval` and `run` never return values computed against stale upstream definitions or invalidated prerequisite selections
- `FrozenFn` snapshots evaluate Chebyshev coefficients directly without reading a rebuilt `sel.Program`'s uninitialized parameter store
