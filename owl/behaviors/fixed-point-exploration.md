# fixed-point-exploration

loading `sel2rtl` hardware trace archives or compiling and sweeping fixed-point word formats live inside a session.

## flow

1. to inspect pre-compiled hardware runs without `sel2rtl` installed, the user runs `:use <path_to_traces.npz_or_dir>` or `Session.load_traces(path)`.
2. [data-and-fixed](../components/data-and-fixed.md) validates `_meta` inside each `*_traces.npz`, binds scaled fixed-point arrays (`<reg>_q<m>_<f>`, `<reg><f>`, `<reg>`) and float shadow arrays (`float_<reg>`) into [session](../components/session.md) data, and populates [artifacts](../components/artifacts.md) so `:step`, `:compare`, and `:plot` work directly on hardware registers.
3. to compile live from the prompt (`sellab[rtl]`), the user runs `:fixed fn(stream) Qm.f [bound=B] [reg=R]` (or a format sweep `:fixed fn(stream) frac=a..b (n) [int=M] [width=W] [plot stall(R)|error(R)] [ref <expr>]`).
4. [data-and-fixed](../components/data-and-fixed.md) imports `sel2rtl.slice` lazily, resolves stream arrays from `Session.data` or `Session.eval`, writes the current session's `.sel` source and a synthesized sidecar into a temporary directory, and calls `sel2rtl.slice.build`.
5. when the build succeeds, [data-and-fixed](../components/data-and-fixed.md) reads back the generated `*_traces.npz`, extracts stall clocks and error-growth notes, binds the scaled register and float traces into [session](../components/session.md) and [artifacts](../components/artifacts.md), prints the verdict line, and draws either the 2-panel trajectory + `|reg - float|` log-error figure (single format) or the stall-clock / max-error vs. fraction-bits curve (format sweep).

## failure modes

- **`sel2rtl` not installed**: calling `:fixed`, `Session.fixed`, or `Session.fixed_sweep` raises `ImportError` instructing the user to install `pip install 'sellab[rtl]'`; `:use` on existing `*_traces.npz` files continues to work without `sel2rtl`.
- **missing or scalar stream input**: `_stream_data` raises `ValueError` naming the unbound or scalar stream argument before invoking `sel2rtl`.
- **build refused by `sel2rtl` (overflow, constant out of word, drift > bound, or unsupported construct)**: `run_fixed` catches the refusal and returns `FixedRun(status="refused", message=...)`; single builds render a red refusal figure displaying the exact reason, and format sweeps plot red `x` markers at refused fraction widths while drawing the remaining valid formats.
- **malformed `.npz` archive**: `read_traces` raises `ValueError` if a `.npz` file lacks a `_meta` JSON entry written by `sel2rtl`.
