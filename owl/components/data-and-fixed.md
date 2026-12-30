# data-and-fixed

named dataloader registry, zero-dependency `sel2rtl` trace archive reader, and optional live fixed-point hardware compiler and format sweeper.

## state

- registered loader map binding dataset names to `{symbol_or_start: array}` builders and optional display hints (such as `{"cmap": "gray"}`)
- `TraceBundle`: aligned `float64` fixed-point and float shadow trajectories, provenance-tagged `Artifact` entries, metadata, and index-0 alignment tags
- `FixedRun` and `FixedSweepResult`: build or refusal status, Q-format widths, worst-case errors against `sel.Program` and float64, per-register stall clocks, error-growth flags, and trace arrays

## capabilities

- register and load named dataset recipes (`register_loader`, `loader_names`, `load_data`), binding data arrays, `"start <unknown>"` initial iterates, and default colormap hints [partial: of the 19 built-in loaders, all but `pll`, `slowrl`, and `transport` require a local `sel` checkout at `$SEL_REPO`, `../selection-calculus/sel`, or `~/dev/selection-calculus/sel`]
- load single `*_traces.npz` archives or trace directories (`load_traces`, `read_traces`) without `sel2rtl` installed, binding `<reg>_q<m>_<f>`, `<reg><f>`, `<reg>`, and `float_<reg>` while preserving recurrence (`index 0 = initial state`) vs. map/eval (`index 0 = first sample`) alignment
- compile and simulate a session recurrence at a signed `Qm.f` format (`Session.fixed`, `:fixed fn(d) Q8.16 [bound=0.05] [reg=x]`) via `sel2rtl.slice.build` when `sellab[rtl]` is installed, publishing traces into `Session.data` and [artifacts](artifacts.md) and plotting trajectory + log-error panels (or a red refusal card on `sel2rtl` refusal); `bound` defaults to 0.05
- sweep fractional bit widths (`Session.fixed_sweep`, `:fixed fn(d) frac=a..b (n) ...`, `:add fixed ...`), plotting stall clock or max error across formats of 8 integer bits unless `int=` or `width=` says otherwise, with red `x` markers at refused widths and optional `ref` curves [partial: `:fixed` compiles unscheduled single-function streamed recurrences without `--prove` formal checks; `:save name.v` keeps the module of the last single build]

## interfaces

exposes:
- `sellab.register_loader(name, fn=None, *, display=None)`, `sellab.loader_names()`, `sellab.load_data(name)`
- `sellab.load_traces(path)` -> `TraceBundle`
- `Session.fixed(call, fmt, *, bound=0.05, register=None)` -> `FixedRun`
- `Session.fixed_sweep(call, fracs, *, int_bits=8, width=None, bound=0.05, register=None, metric="stall", ref=None)` -> `FixedSweepResult`

depends on:
- [session](session.md) and [artifacts](artifacts.md)
- optional `sel2rtl` (`sellab[rtl]`), imported lazily on `fixed` / `fixed_sweep`

## invariants

- importing `sellab` or loading `*_traces.npz` via `:use` / `load_traces` never imports `sel2rtl`
- refused fixed-point builds return `FixedRun(status="refused")` values rather than raising unhandled exceptions in the REPL
- `refused` means `sel2rtl` judged the format or program; a crash inside the build is an error, not a verdict [not-implemented: any exception from `sel2rtl.slice.build` is recorded as `refused`]
