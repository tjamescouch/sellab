# repl

interactive terminal and programmatic command processor that drives a [session](session.md), renders evidence-stamped figures via [selplot](selplot.md), and composes multi-panel layered figures.

## state

- active `Session`, multiline continuation buffer, last solved witness and selection name, and last rendered figure or error
- display state: `:hold` curve-overlay axes, active multi-panel figure builder, artifact walk cursor, colormap override, window/level range, and `-- xaxis:` label

## capabilities

- accept pasted multi-statement `.sel` files and indented continuation blocks (`feed`, `flush`, `loop`) with identical comment and `-- xaxis:` handling to `:load`
- solve and plot when a selection name is entered: evaluate the program's non-selection `picture` definition (paired with `picture_x` and `-- xaxis:` when present) wrapped with witness evidence, fall back loudly to `selplot.plot(w)` if `picture` fails, and stamp unconverged figures with a red warning banner
- evaluate and print non-selection `.sel` expressions entered at the prompt
- execute colon commands across session management (`:load`, `:data`, `:use`, `:start`, `:warm`, `:defs`, `:new`/`:reset`, `:help`, `:q`/`:quit`/`:exit`), plotting and sweeps (`:plot`, `:hold`, `:follow`, `:refine`, `:fixed`, `:save`, `:dark`/`:light`, `:cmap`), diagnostic views (`:landscape`, `:contour`, `:spectrum`, `:resid`, `:hist`, `:cloud`), artifact inspection (`:artifacts`, `:step`, `:rotate`, `:slice`, `:wl`, `:compare`), and multi-panel figure construction (`:panel`, `:add`, `:figure`)
- keep desktop GUI figure windows responsive while waiting at the POSIX terminal prompt, with immediate `Ctrl-C` interruption that flushes queued paste buffers
- stream a live terminal `Session` to the browser viewer over a local WebSocket (`:serve [port|off]`), on 127.0.0.1 only, refusing any other Host or Origin and any socket without the token in the printed address; the page can look, not run; a value read from a solve carries that solve's evidence line in its origin; nothing a browser asks for, or a tab closed in the middle of a download, prints at the prompt; it needs a checkout of the repository, since the viewer is not in the installed package

## interfaces

exposes:
- `sellab` CLI entrypoint (`sellab [-h|--help] [-V|--version] [FILE.sel ...]`)
- `Repl(session=None)` with `r.feed(line)`, `r.flush()`, `r.command(line)`, `r.show(witness, subject=None)`, and `r.loop()`

depends on:
- [session](session.md), [selplot](selplot.md), [artifacts](artifacts.md), and [data-and-fixed](data-and-fixed.md)

## invariants

- entering a definition (`name = ...`) or strategy (`name via ...`) never triggers a solve; only evaluating a selection or an expression referencing it solves
- `session.notes` are drained and printed immediately after every command or solve
- `:save` warns explicitly when the preceding solve errored so an older figure is never mistaken for the failed run
- `:follow` marks an interior minimum star only when `0 < argmin < len - 1`, never at a sweep endpoint
- `:follow` never stars a point whose solve did not converge [not-implemented: the star goes to the lowest value, stalled or not]
- `:new` starts clean: it clears definitions, data, witnesses, starts, artifacts, the `-- xaxis:` label, the colormap, the window/level, `:hold`, and any half-built `:panel` figure [not-implemented: the colormap, window/level, `:hold`, and half-built figure survive it, so an old panel joins the next `:figure`]
