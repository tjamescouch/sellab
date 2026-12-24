# The gallery's page: a sel REPL in the browser

`index.html` is sel at a prompt, solved in the tab by
[sel2metal](https://github.com/tjamescouch/sel2metal)'s browser build. Every
value and every solved unknown is listed and can be opened in a viewer.

Everything here except `examples.json` and this file is copied, unchanged,
from sel2metal's `web/` at commit `137b8f6` (`repl.html` is `index.html`
here), built with Emscripten 7.0.5. To refresh: build there with
`make WASM=1 web` and `make WASM=1 WEBGPU=1 web`, then copy the same files.
`THIRD-PARTY-NOTICES.md` covers what the two `.wasm` files contain.

`examples.json` lists every row of `../manifest.json`:

- with `seconds`: the browser build solves it. The figure is one run on the
  CPU module on an M3 Ultra, shown beside the example and during the run.
  The program is fetched from sel's repository.
- without: it is not solved here, `why` says why, and the page draws the
  tensors in `../files/<name>/data/` that sellab exported.

Locally: `python -m http.server` in `examples/`, then `localhost:8000/viewer/`.
