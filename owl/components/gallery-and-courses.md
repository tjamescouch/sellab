# gallery-and-courses

driverless gallery replay pipeline, zero-backend browser WASM/WebGPU REPL and tensor viewer, and reproducible graduate laboratory courses.

## state

- `examples/manifest.json`, `examples/figures.txt`, `examples/views.json`, and `examples/files/<name>/` (rendered PNGs, markdown pages, and `data/index.json` + `.bin` tensor walks)
- `examples/viewer/`: static HTML/ES-module browser studio bundling `sel2metal` WASM and WebGPU runtimes and `examples.json`
- `courses/<course-slug>/lab<NN>-<topic>/`: 7 graduate courses (37 labs) with instructor guides, `figures.txt` REPL recipes, reproducible drivers, and committed `handouts/` figures

## capabilities

- replay every bare `.sel` program from `sel`'s example corpus line-by-line through [repl](repl.md) with zero per-example Python glue (`examples/run_one.py`, `examples/make_gallery.py`), emitting default witness plots, `picture` plots, `:panel`/`:add`/`:figure` scripts, diagnostic views, and binary artifact walks
- run an interactive `.sel` REPL and `:panel`/`:add`/`:figure` player client-side in the browser (`examples/viewer/index.html`) via `sel2metal` WASM/WebGPU with canvas curves, window/level image sliders, and 3-axis MPR volume sliders [partial: examples too large or unsupported for in-tab `sel2metal` solving display pre-exported `examples/files/<name>/data/` binary tensors, 3D volume orbit rendering is not implemented, and WASM/WebGPU bundles are copied manually from `sel2metal`]
- step through `courses/*/*/figures.txt` and arbitrary `.sel` notebooks interactively in the browser via a zero-backend notebook / WebGPU live transcript player with editable cells, per-step playback, and shareable URL state [not-implemented: zero-backend browser notebook / WebGPU live transcript player for interactive .sel figures]
- replay all 37 course lab `figures.txt` recipes headlessly (`courses/replay.py --write` / `--check`), 91 figures in all, failing CI on any REPL error, empty figure, or missing handout PNG; `--check` does not compare the drawing with the committed PNG

## interfaces

exposes:
- `python examples/run_one.py <example_dir> <out.png>` and `python examples/make_gallery.py`
- `examples/viewer/index.html` (static web app supporting `?ex=<name>&k=<key>` deep links) [partial: `?ex=` opens the example; `&k=` is ignored]
- `python courses/replay.py --write | --check [--only LAB,...]`

depends on:
- [repl](repl.md), [session](session.md), [selplot](selplot.md), [artifacts](artifacts.md), and [data-and-fixed](data-and-fixed.md)
- prebuilt `sel2metal` WASM/WebGPU modules in `examples/viewer/`

## invariants

- gallery programs feed through `Repl.feed` / `Repl.flush` identically to interactive user input, with any driverless failure recorded honestly in `manifest.json`
- CI replays `hello`, `pendulum`, `color`, and `tunneling` and fails if a row's status, chosen target, picture kind, or set of views that draw differs from `manifest.json`; the other 67 of its 71 rows are checked only when the gallery is rebuilt
- every manifest row is offered in the browser viewer, with either a measured solve time or a warning and exported tensors to fall back on
- every `courses/*/*/figures.txt` recipe executes with zero `Repl` errors and produces a non-empty figure under `courses/replay.py --check`
