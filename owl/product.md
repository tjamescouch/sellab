# sellab

interactive repl, session layer, figure builder, and witness-plotting library for selection calculus.

## components

- [selplot](components/selplot.md) - three-stage library that inspects solved witnesses, builds declarative plot specs and diagnostic views, and draws figures
- [session](components/session.md) - incremental sel program builder with in-place redefinition, transitive witness invalidation, continuation sweeps, and resolution checks
- [repl](components/repl.md) - interactive command loop, continuation prompt, multi-panel layer builder, and live window event hook
- [artifacts](components/artifacts.md) - rank-polymorphic tensor artifact collection, imaging controls, side-by-side comparison, and binary walk export
- [data-and-fixed](components/data-and-fixed.md) - named dataloader registry, fixed-point trace loader, and optional live `sel2rtl` compilation and format sweeps
- [gallery-and-courses](components/gallery-and-courses.md) - driverless sel gallery replay, browser wasm/webgpu repl viewer, and reproducible graduate lab courses

## behaviors

- [solve-and-plot](behaviors/solve-and-plot.md) - defining statements in a session, solving a selection on reference, and rendering an evidence-stamped figure
- [follow-and-refine](behaviors/follow-and-refine.md) - sweeping a parameter with warm continuation and checking basis/quadrature resolution on a finer ladder
- [fixed-point-exploration](behaviors/fixed-point-exploration.md) - compiling or loading fixed-point hardware traces and sweeping fractional bit widths inside the session

## constraints

see [constraints.md](constraints.md)
