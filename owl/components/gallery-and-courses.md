# gallery-and-courses

driverless gallery replay pipeline, zero-backend browser WASM/WebGPU REPL and tensor viewer, and reproducible graduate laboratory courses.

## state

- `examples/manifest.json`, `examples/figures.txt`, `examples/views.json`, and `examples/files/<name>/` (rendered PNGs, markdown pages, and `data/index.json` + `.bin` tensor walks)
- `examples/viewer/`: static HTML/ES-module browser studio bundling `sel2metal` WASM and WebGPU runtimes and `examples.json`
- `courses/<course-slug>/lab<NN>-<topic>/`: 7 graduate courses (37 labs) with instructor guides, `figures.txt` REPL recipes, reproducible drivers, and committed `handouts/` figures

## capabilities

- replay every bare `.sel` program from `sel`'s example corpus line-by-line through [repl](repl.md) with zero per-example Python glue (`examples/run_one.py`, `examples/make_gallery.py`), emitting default witness plots, `picture` plots, `:panel`/`:add`/`:figure` scripts, diagnostic views, and binary artifact walks
- run an interactive `.sel` REPL and `:panel`/`:add`/`:figure` player client-side in the browser (`examples/viewer/index.html`) via `sel2metal` WASM/WebGPU with canvas curves, window/level image sliders, 3-axis MPR volume sliders, and an orbit view of a volume from outside, turned by drag or arrow keys [partial: examples too large or unsupported for in-tab `sel2metal` solving display pre-exported `examples/files/<name>/data/` binary tensors, and WASM/WebGPU bundles are copied manually from `sel2metal`]
- step through `courses/*/*/figures.txt` and arbitrary `.sel` notebooks interactively in the browser via a zero-backend notebook / WebGPU live transcript player with editable cells, per-step playback, and shareable URL state (`examples/viewer/notebook.html`) [partial: CI steps every recipe through the CPU module only, WebGPU being checked by hand on two; the four labs about language models are not offered; `fixed-point-hardware/lab02-pendulum` `before_the_clip` lacks the curves from its Riccati solve because `sel2metal` refuses `(P B) (Bt P)`]
- a notebook cell sees the text of the cells above it and nothing else, and opening a link never runs a cell
- a notebook cell never shows what was made with `h.w` where `h` is a selection, however it is written, and `w` an unknown the solver's answer lists for it: in an expression sel's `.` is contraction, so `h.w` is h times w (9 where w is 3, as the prompt prints), and a cell that needs such an expression is refused with a message naming it and pointing to `:data q = h.w`; in `:data` itself, and as a whole side of `:compare`, `h.w` is a path to the solve's unknown, as at the prompt, and the cell says so (`w of the solve h`); a product of other names, of a local `h`, or written `h . w`, stays a product
- whatever a notebook cell shows (`:panel`, a value, `:compare`, `:landscape`, `:data`) says `NOT CONVERGED` and names the solve when it reads one that `sel2metal` leaves short, infeasible or not finite, directly, through a solve that read it, through the weights of a network, or through a name `:data` bound in a cell above; a run that ends in `adam` or `sgd` without meeting the gradient test says `No convergence verdict (fixed budget)` instead; a solve that was not read is not named, nor one whose unknown shares its name with an argument, an index or an unknown of the reader's own
- in a notebook a network's verdict follows its weights: each weight keeps the record of the fit that wrote it last, a fit writes only the unknowns it solves for (`@[net2]` leaves `net` as it is, and takes on the record of what it read there), and which weights an expression reads is the solver's own answer; where it gives none, every fit that was left short is named
- a notebook cell that reads a solve says `OUT OF DATE: b1 was solved before a1 changed a network it reads` when a fit below that solve and above the cell has since written a network the solve read and did not fit itself, as when two networks are fitted on each other; nothing is solved a second time for it
- a notebook refuses, in place of a number, whatever reads a solve over a network that no fit written above that solve has trained and that it does not train itself, and says which network to fit first: `sel2metal` would solve for that network too and throw the result away, where the prompt solves over the untrained one; so of two networks fitted on each other the first fit is refused until the other network has been fitted by itself above it; a plain read of an untrained network, and a fit of every network it reads (`@ body`, `@[net, net2]`, `@[net] ^[net2]`), are not refused [partial: an unfitted network written inside a function, with no name of its own, is not noticed, and the number shown can differ from the prompt's; and where the solver does not say which weights a cell reads, a sound fit below a refused one is refused too]
- a notebook cell uses the fits written above it, in the order they are written, and never one written below it (the prompt goes by the order they are named); what reads a network is worked out anew in every cell, with the weights the last of them left
- a notebook `:compare` says `NOT the same` and counts the entries that are not finite on one side and different on the other
- replay all 37 course lab `figures.txt` recipes headlessly (`courses/replay.py --write` / `--check`), 91 figures in all, failing CI on any REPL error, empty figure, or missing handout PNG; `--check` does not compare the drawing with the committed PNG

## interfaces

exposes:
- `python examples/run_one.py <example_dir> <out.png>` and `python examples/make_gallery.py`
- `examples/viewer/index.html` (static web app supporting `?ex=<name>&k=<key>` deep links; `&k=` opens that exported tensor)
- `examples/viewer/notebook.html` (`#lab=<course>/<lab>&fig=<section>&at=<cell>` or `#cells=<packed cells>`)
- `python courses/replay.py --write | --check [--only LAB,...]`

depends on:
- [repl](repl.md), [session](session.md), [selplot](selplot.md), [artifacts](artifacts.md), and [data-and-fixed](data-and-fixed.md)
- prebuilt `sel2metal` WASM/WebGPU modules in `examples/viewer/`

## invariants

- gallery programs feed through `Repl.feed` / `Repl.flush` identically to interactive user input, with any driverless failure recorded honestly in `manifest.json`
- CI replays `hello`, `pendulum`, `color`, and `tunneling` and fails if a row's status, chosen target, picture kind, or set of views that draw differs from `manifest.json`; the other 67 of its 71 rows are checked only when the gallery is rebuilt
- every manifest row is offered in the browser viewer, with either a measured solve time or a warning and exported tensors to fall back on
- every `courses/*/*/figures.txt` recipe executes with zero `Repl` errors and produces a non-empty figure under `courses/replay.py --check`
