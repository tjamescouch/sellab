# sellab

interactive repl, incremental session layer, multi-panel figure builder, and evidence-stamped witness-plotting library for selection calculus.

## components

- [selplot](components/selplot.md) - three-stage library that inspects solved witnesses, builds backend-free plot specs and diagnostic views, and draws figures
- [session](components/session.md) - incremental `.sel` program manager with in-place redefinition, transitive witness invalidation, continuation sweeps, and basis checks
- [repl](components/repl.md) - interactive command processor, multiline prompt, layered figure builder, and responsive gui event hook
- [artifacts](components/artifacts.md) - rank-polymorphic tensor collection, volume slice viewer, side-by-side comparator, and binary walk exporter
- [data-and-fixed](components/data-and-fixed.md) - named dataloader registry, zero-dependency `sel2rtl` trace reader, and live fixed-point hardware sweeps
- [gallery-and-courses](components/gallery-and-courses.md) - driverless `.sel` gallery replay, zero-backend browser wasm/webgpu studio, and graduate lab courses

## behaviors

- [solve-and-plot](behaviors/solve-and-plot.md) - defining statements in a session, solving a selection, and rendering an evidence-stamped figure
- [follow-and-refine](behaviors/follow-and-refine.md) - sweeping a parameter with warm continuation and checking spectral/quadrature resolution on a finer ladder
- [fixed-point-exploration](behaviors/fixed-point-exploration.md) - loading or compiling fixed-point hardware traces and sweeping fractional bit widths live

## constraints

see [constraints.md](constraints.md)
