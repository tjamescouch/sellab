# The gallery's page: a sel REPL in the browser

`index.html` is sel at a prompt, solved in the tab by
[sel2metal](https://github.com/tjamescouch/sel2metal)'s browser build. Every
value and every solved unknown is listed and can be opened in a viewer.

Everything here except `examples.json` and this file is copied, unchanged,
from sel2metal's `web/` at commit `3550f0f` (`repl.html` is `index.html`
here), built with Emscripten 7.0.5. To refresh: build there with
`make WASM=1 web` and `make WASM=1 WEBGPU=1 web`, then copy the same files.
`THIRD-PARTY-NOTICES.md` covers what the two `.wasm` files contain.

Changed here since, and to be carried into sel2metal's `web/` before the
next refresh, or a refresh undoes them (`tests/test_artifact_gaps.py` then
fails):

- `data.mjs`: `decode` reads the byte that marks an entry that is not
  finite, and `bindings` leaves out what is not finite and says so.
- `repl.mjs`: reads an exported tensor with `decode`.

`examples.json` lists every row of `../manifest.json`:

- with `seconds`: the figure is one run on the CPU module on an M3 Ultra,
  shown beside the example and during the run; five seconds and over is
  warned of as a long solve.
- without: it is still run when asked, after the warning in `warn` (no
  measured time, expected to be refused, may run out of memory). If it
  fails or is stopped, the page draws the tensors in `../files/<name>/data/`
  that sellab exported.

An entry with `script` gets its picture from sellab's own figure script:
the page reads that example's section of `../figures.txt` and puts it in
the box under the program, and Run plays it (`:panel`, `:add`, `:figure`).
An example sellab has no script for gets one from `figures.txt` here, in the
same language.

Locally: `python -m http.server` in `examples/`, then `localhost:8000/viewer/`.
