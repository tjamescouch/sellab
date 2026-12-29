# data-and-fixed

named dataloader registry for external example datasets, zero-dependency `sel2rtl` trace archive reader, and optional in-session fixed-point RTL compiler and format sweeper.

## state

- `REGISTRY` and `DISPLAY`: process-wide map of loader names to callables returning `{symbol_or_start: value}` dicts and optional display hints (e.g., `{"cmap": "gray"}`)
- `TraceBundle`: aligned `float64` fixed-point and float shadow arrays, provenance-tagged `Artifact` entries, run metadata dicts, and index-0 alignment summary
- `FixedRun` and `FixedSweepResult`: build/refusal status, Q-format dimensions, max errors against `sel.Program` and float64, per-register stall clocks, growing-error flags, and trace arrays

## capabilities

- register and load named dataset recipes (`register_loader`, `loader_names`, `load_data`), binding plain keys into `Session.data`, `"start <unknown>"` keys into `Session._user_starts`, and display hints into `Repl.cmap` when unset [partial: built-in loaders backed by external files or `reference.py` helpers require a local `sel` checkout at `$SEL_REPO`, `../selection-calculus/sel`, or `~/dev/selection-calculus/sel`]
- read single `*_traces.npz` files or directories of trace archives (`load_traces`, `read_traces`) with zero dependency on `sel2rtl`, binding `<reg>_q<m>_<f>`, `<reg><f>` (when fraction `f` is unique), `<reg>` (for single-file loads), and `float_<reg>` while preserving recurrence (`index 0 = initial value`) vs. map/eval (`index 0 = first step`) alignment
- compile and simulate a session's sel recurrence function at a `Qm.f` format (`Session.fixed`, `:fixed fn(d) Q8.16 [bound=0.05] [reg=x]`) via `sel2rtl.slice.build` when `sellab[rtl]` is installed, publishing scaled traces to `Session.data` and [artifacts](artifacts.md) and drawing trajectory + log-error panels (or a red refusal card when `sel2rtl` refuses the build)
- sweep fractional bit widths (`Session.fixed_sweep`, `:fixed fn(d) frac=a..b (n) [int=8] [width=W] [plot stall(x)|error(x)] [ref expr]`, and `:add fixed ...`), plotting stall clock or max error across formats alongside refused-format markers and optional theoretical reference curves [partial: `:fixed` builds single-function streamed recurrences without schedules, formal `--prove` checks, or Verilog file export out of its temporary build directory]

## interfaces

exposes:
- `sellab.register_loader(name, fn=None, *, display=None)`, `sellab.loader_names()`, `sellab.load_data(name)`
- `sellab.load_traces(path)` / `_traces.read_traces(path)` -> `TraceBundle`
- `Session.fixed(call, fmt, *, bound=0.05, register=None)` -> `FixedRun`
- `Session.fixed_sweep(call, fracs, *, int_bits=8, width=None, bound=0.05, register=None, metric="stall", ref=None)` -> `FixedSweepResult`

depends on:
- [session](session.md) and [artifacts](artifacts.md)
- optional `sel2rtl` package (`sellab[rtl]`), imported lazily only when `fixed` or `fixed_sweep` runs

## invariants

- importing `sellab` or loading `*_traces.npz` via `:use` / `load_traces` never imports or requires `sel2rtl`
- refused fixed-point builds in `run_fixed` and `sweep_fixed` return structured `FixedRun(status="refused")` objects rather than crashing the REPL session
