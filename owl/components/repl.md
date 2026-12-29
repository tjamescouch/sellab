# repl

interactive terminal and programmatic command processor that drives a [session](session.md), renders figures via [selplot](selplot.md), and builds multi-panel layered figures.

## state

- active `Session`, multi-line continuation buffer (`_buf`, `_base`), last solved witness and name (`last_witness`, `last_name`), last rendered figure and error (`last_fig`, `last_error`)
- display state: curve overlay mode (`hold`, `_hold_fig`, `_hold_axis`), in-progress multi-panel `Builder` (`_build`), artifact walk cursor (`_step_idx`), colormap override (`cmap`), window/level tuple (`wl`), and `-- xaxis:` label (`_xaxis`)

## capabilities

- accept pasted multi-statement sel files and indented continuation blocks (`feed`, `flush`, `loop`), matching `:load` semantics comments-and-all
- solve and plot when a selection name is entered: prefer the program's own non-selection `picture` definition (paired with companion `picture_x` and `-- xaxis:` label when present) wrapped with witness evidence, falling back to `selplot.plot(w)` with a loud notice if `picture` errors, and stamping unconverged figures with a red warning banner
- evaluate and print non-selection sel expressions entered at the prompt
- execute colon commands:
  - session & data: `:load`, `:data`, `:use`, `:start`, `:warm`, `:defs`, `:new`/`:reset`, `:help`, `:q`/`:quit`/`:exit`
  - plotting & sweeps: `:plot` (witness subject, array expression, or 1D/2D ranged expression), `:hold [on|off]`, `:follow` (linear, list, or `(n log)` sweeps with `plot <expr>`, `ref <expr>`, and bracketed minimum annotation), `:refine`, `:fixed`, `:save`, `:dark`/`:light`, `:cmap`
  - diagnostic views: `:landscape`, `:contour`, `:spectrum`, `:resid`, `:hist`, `:cloud` (printing `extras["say"]` alongside the plot)
  - artifact inspection: `:artifacts`, `:step`, `:rotate`, `:slice`, `:wl`, `:compare`
  - multi-panel builder (`_figure.py`): `:panel title ; xlabel ; ylabel [; options]`, `:add <kind> ...` (sampling layers immediately from current session state across `curve`, `fill`, `path`, `points`, `bars`, `image`, `lines`, `stream`, `arrows`, `surface`, `floor`, `zero`, `levels`, `follow`, and `fixed`), and `:figure [title]`
- keep GUI plot windows responsive during `input()` on POSIX terminals while ensuring `Ctrl-C` interrupts immediately and flushes pending pasted lines (`_prompt.py`)
- stream a live terminal `Session` to the browser viewer over a local WebSocket (`:serve`) [not-implemented: noted as an open tier in `NOTES.md`; browser viewing currently uses exported static walks or in-tab WASM solving]

## interfaces

exposes:
- `sellab` CLI entry point (`sellab [-h|--help] [-V|--version] [FILE.sel ...]`)
- `Repl(session=None)` with `r.feed(line)`, `r.flush()`, `r.command(line)`, `r.show(witness, subject=None)`, and `r.loop()`

depends on:
- [session](session.md), [selplot](selplot.md), [artifacts](artifacts.md), and [data-and-fixed](data-and-fixed.md)

## invariants

- typing a definition (`name = ...`) or strategy (`name via ...`) never triggers a solve; only referencing a selection or an expression reading it solves
- `session.notes` (such as dropped or failed `:start` warnings) are always drained and printed immediately after the command or solve that triggered them
- `:save` warns explicitly if the most recent solve errored so an earlier figure is never silently mistaken for the failed run's output
- `:follow` marks an interior minimum star only when the minimum lies strictly inside the swept range (`0 < argmin < len - 1`), never at a boundary endpoint
