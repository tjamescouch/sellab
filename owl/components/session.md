# session

incremental `.sel` program manager supporting in-place redefinition, transitive witness caching and invalidation, warm continuation sweeps, and discretization refinement.

## state

- ordered statement map preserving definition positions across replacements (`def`, `via`, `decl`)
- bound data map (`data`), base directory (`base_dir`), optional `.sel.yaml` sidecar path, warm-start toggle (`warm`), user `:start` expressions, and pending user-facing warning `notes`
- live `sel.Program` instance, cached witnesses, surviving `FrozenFn` Chebyshev closures, trained module weights, captured `where` recurrence registers, fixed-point run records, and ordered [artifacts](artifacts.md)

## capabilities

- define or replace top-level `.sel` definitions, indexed families, shape declarations, `via` strategies, and standalone `where` blocks (`define`, `try_define`), rolling back cleanly on parse errors without losing cached witnesses; both accept a statement that names something not defined yet, and `try_define` also builds the whole program at once
- load `.sel` files atomically (`load`): one bad line restores the source, order, base directory, and sidecar; resolves relative dataset paths beside the first loaded file and auto-loads `<first>.sel.yaml`
- bind non-shadowing definitions directly into the active `sel.Program`, or rebuild cleanly while preserving unaffected function witnesses as store-independent `FrozenFn` closures and carrying trained module weights forward, each under one key for life
- invalidate cached witnesses and captured `where` registers transitively whenever an upstream definition, published unknown (including inline `?w` parameters), `via` line, `:start` seed, or `:data` tensor changes, and every witness that read weights an invalidated one had trained; the arguments and weights a layer declares are its own, so a new global of such a name changes nothing
- solve selections lazily on `run(name, start=None)`, solving uncached prerequisites in definition order and retrying uncertified witnesses from their last iterate when `warm` is enabled
- project `:start` expressions onto Chebyshev bases for function unknowns of any number of variables or evaluate tensor/scalar starts directly, appending explicit fallback notices to `session.notes` when a start fails or drops on re-discretization
- evaluate arbitrary `.sel` expressions (`eval`, `registers`) and vectorized N-D coordinate grids (`sample`), capturing closure `where` recurrence arrays into session scope and [artifacts](artifacts.md)
- sweep a constant or data binding (`follow`) with warm continuation from each step's witness to the next, leaving the session at the last value and recording per-step witnesses, objectives, optional `expr` values, and optional scalar `ref` benchmarks
- test Chebyshev basis and quadrature convergence (`refine`) over 2 levels by default: each size in `cheb(...)` grows by half, in an even step of at least 4 (8 to 14, 16 to 26, 34 to 52), with `quad >= 2 * max_degree + 6`; `resolved` means the last level moved the objective by less than `tol = 1e-4`, relative to `1 + |objective|`; a function unknown on `sel`'s default basis starts from that basis, `cheb(24)` per variable [partial: array/data refinement requires passing explicit keyword ladders from Python]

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
- parse errors never mutate existing definitions or invalidate cached witnesses, in `define`, `try_define` and `load` alike; a block of several statements lands whole or not at all
- `eval`, `sample` and `run` never read stale upstream definitions or invalidated prerequisite witnesses
- every program of a session reads a network's weights through one gate, `Weights.read`, which gives those of the last solve to train them, or refuses, naming the solve to run again; so no reader (value, plot, layer, sweep, `:data`, `:compare`, `:serve`, export) can show weights that are out of date or, after a fit was invalidated, the ones the network was made with
- one record holds, for each solve in force, the weights it trained and the weights it read with the solve that made them; a reader solves again whatever it rests on, and only a solve that succeeds enters the record: one that fails or is interrupted leaves every later reader with the same error
- of several solves that train one network the one named last has it, and naming an earlier one again puts its weights back; a solve that rested on the weights replaced is invalidated, except one the new solve was itself solved from (networks fitted on each other)
- an answer lapses with whatever it was solved from and with the fit that now holds a network it read, unless a newer fit was solved from that answer, which then says that the network has been refitted; an earlier fit named again is put back as it was, or, where putting it back would let go the fit that holds a network it read, solved again; it is never put back in part
- a reader solves again only the fit in force of each network it needs, so in any ring of networks fitted on each other one naming, edit or read ends in an answer after a bounded number of solves; the fit that has to come first starts from the untrained network, and a note names it
- of two fits that rest on each other, the one whose network the other has changed since stands but is no longer plainly `converged`: its verdict adds `a1 has refitted net since`, which every reader carries (a plot, `:compare`, `:serve`, a solve that reads it), and the prompt says it under each value and `:data` read from it; it ends when that fit is named again, which solves it once from the networks as they are; no reader solves such a pair in turns
- `refine` refuses a selection that reads a weight it does not train, by the record of its own solve, so a fit may train its network through a helper or under another name; `fixed` refuses a function that reads a network; both work from the program's text, which holds no weights
- `FrozenFn` snapshots evaluate Chebyshev coefficients directly without reading a rebuilt `sel.Program`'s uninitialized parameter store
