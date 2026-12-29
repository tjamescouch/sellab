# gallery-and-courses

driverless gallery replay pipeline, static browser WASM/WebGPU REPL and tensor viewer, and reproducible graduate laboratory courses.

## state

- `examples/manifest.json`, `examples/figures.txt`, `examples/views.json`, and `examples/files/<name>/` (rendered PNGs, per-example markdown pages, and `data/index.json` + `.bin` tensor walks)
- `examples/viewer/`: static HTML/ES-module browser app bundling `sel2metal` WASM and WebGPU runtimes (`sel2metal-wasm.wasm`, `sel2metal-webgpu.wasm`) and `examples.json`
- `courses/<course-slug>/lab<NN>-<topic>/`: instructor guides, `figures.txt` REPL recipes, reproducible Python drivers, and `handouts/` outputs across 7 courses (37 labs)

## capabilities

- replay every bare `.sel` program from `sel`'s example corpus line-by-line through [repl](repl.md) with no Python driver (`examples/run_one.py`, `examples/make_gallery.py`), recording default witness plots, `picture` plots (42 of 71 examples define inline `picture`; all 71 draw a default picture), `:panel`/`:add`/`:figure` scripts, diagnostic views, and exported binary artifact walks
- run an interactive sel REPL and `:panel`/`:add`/`:figure` script player directly in the browser tab (`examples/viewer/index.html`) via `sel2metal` WASM/WebGPU, with interactive canvas curves, window/level image controls, and 3-axis MPR volume sliders [partial: examples too heavy or unsupported for in-browser `sel2metal` solving fall back to displaying the pre-exported `examples/files/<name>/data/` binary tensors; a 3D WebGL/Three.js volume orbit view is not implemented; WASM/WebGPU bundles are prebuilt snapshots copied manually from `sel2metal`]
- replay every course lab's `figures.txt` recipe in a fresh headless `Repl` (`courses/replay.py --write` / `--check`), failing on any REPL error, missing figure, or missing committed handout PNG

## interfaces

exposes:
- `python examples/run_one.py <example_dir> <out.png>` and `python examples/make_gallery.py`
- `examples/viewer/index.html` (served statically, supporting `?ex=<name>&k=<key>` deep links)
- `python courses/replay.py --write | --check [--only LAB,...]`

depends on:
- [repl](repl.md), [session](session.md), [selplot](selplot.md), [artifacts](artifacts.md), and [data-and-fixed](data-and-fixed.md)
- prebuilt `sel2metal` WASM/WebGPU modules in `examples/viewer/`

## invariants

- gallery rows execute through `Repl.feed` / `Repl.flush` identically to text pasted by a user; any failure in driverless mode is recorded honestly in `manifest.json`
- every figure recipe in `courses/*/*/figures.txt` must execute without `Repl` errors and produce a non-empty figure under `courses/replay.py --check`
