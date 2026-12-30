# fixed-point-exploration

loads pre-built `sel2rtl` hardware trace archives or compiles and sweeps fixed-point `Qm.f` word formats live inside a session.

## flow

1. to inspect pre-compiled RTL traces without `sel2rtl`, user runs `:use <traces.npz_or_dir>` or `Session.load_traces(path)`.
2. [data-and-fixed](../components/data-and-fixed.md) validates `_meta` inside each `*_traces.npz` and binds scaled fixed-point registers (`<reg>_q<m>_<f>`, `<reg><f>`, `<reg>`) and float shadows (`float_<reg>`) into [session](../components/session.md) and [artifacts](../components/artifacts.md).
3. to compile live (`sellab[rtl]`), user runs `:fixed fn(stream) Qm.f [bound=B] [reg=R]` or `:fixed fn(stream) frac=a..b (n) [int=M] [width=W] [plot stall(R)|error(R)] [ref <expr>]`.
4. [data-and-fixed](../components/data-and-fixed.md) imports `sel2rtl.slice` lazily, resolves stream arrays from `Session.data` or `Session.eval`, writes the session's `.sel` source and temporary sidecar, and calls `sel2rtl.slice.build`.
5. on success, [data-and-fixed](../components/data-and-fixed.md) loads the emitted `*_traces.npz`, binds register and float traces into [session](../components/session.md) and [artifacts](../components/artifacts.md), prints stall-clock and drift metrics, and renders either the 2-panel trajectory + `|reg - float|` log-error plot or the fraction-width sweep curve.

## failure modes

- `sel2rtl` not installed when `:fixed` runs: raises `ImportError` pointing to `pip install 'sellab[rtl]'`, while `:use` on existing `*_traces.npz` archives continues working.
- unbound or scalar stream argument: raises `ValueError` naming the stream before calling `sel2rtl`.
- `sel2rtl` refuses a format (word overflow, out-of-range constant, drift > `bound`, or unsupported syntax): returns `FixedRun(status="refused", message=...)`, drawing a red refusal card for single builds or red `x` markers at refused widths in format sweeps.
- `.npz` archive missing `_meta`: raises `ValueError` naming the file.
- format that is not `Qm.f` with `m >= 1` and `m + f >= 2`: raises `ValueError` naming the format before calling `sel2rtl`.
