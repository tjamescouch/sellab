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
- `starter.mjs`, and what `repl.mjs` and `index.html` do with it: opened with
  no `?ex=`, the page starts on a regression that is already filled in, solved
  and drawn, with its formula in TeX above the sel. The formula follows the
  model: `variantOf` says which one, and the page says so when the reader has
  changed it to something else.
- `formulas.mjs`, `formulas/`, and what `repl.mjs` and `index.html` do with
  them: an example's formula, in TeX, is above its sel in the box and in the
  folded program of a run. When the program is edited the formula is dimmed
  and says it is the one the program started from. A formula wider than its
  box is made smaller, down to 12 px, and then scrolls.
- `index.html`: on a narrow screen the tensors are behind a button and the
  header is shorter.
- `figure.mjs`: the pointer's reading allows for a picture drawn smaller.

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

`formulas/<name>.json` is made from the example's program by sel's own
parser, never by hand: `python tools/make_formulas.py path/to/sel`, with
KaTeX installed for node (`npm install katex`), after an example is added or
its program changes in the sel repository. `tests/test_formulas.py` checks them.

Locally: `python -m http.server` in `examples/`, then `localhost:8000/viewer/`.
