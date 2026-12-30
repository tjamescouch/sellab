# The gallery's page: a sel REPL in the browser

`index.html` is sel at a prompt, solved in the tab by
[sel2metal](https://github.com/tjamescouch/sel2metal)'s browser build. Every
value and every solved unknown is listed and can be opened in a viewer.

`notebook.html` is a notebook of `.sel` cells, solved the same way. It opens
the sections of the course labs' `figures.txt`, or a `.sel` file from this
machine, and runs them a cell at a time or plays them through. A cell sees
the cells above it as they are written at that moment, and nothing else.
Of two fits of one network it uses the one written last (the prompt, the one
named last), and never one in a cell below. The
address holds the lab, the section and the place, or every cell once one is
edited, so a link opens what was on screen; opening one never runs it.

`index.html` also takes `?ex=<name>&k=<key>`, which opens one exported tensor
of that example, and shows what a `sellab` session makes when `:serve`
printed the address.

These are sellab's own: `examples.json`, `figures.txt`, `notebook.html`,
`notebook.mjs`, `cells.mjs` (what a cell means), `npz.mjs` (reads `.npz`
traces), `orbit.mjs` (a volume seen from outside), `live.mjs` (the other end
of `:serve`), and `courses.json`, which `python make_courses.py` writes and
must be run again when a lab gains or loses a section. The labs about
language models are not in it.

The rest, except this file, is copied from sel2metal's `web/` at commit
`3550f0f` (`repl.html` is `index.html` here), built with Emscripten 7.0.5. To
refresh: build there with `make WASM=1 web` and `make WASM=1 WEBGPU=1 web`,
then copy the same files. `THIRD-PARTY-NOTICES.md` covers what the two
`.wasm` files contain.

Changed here since, and to be carried into sel2metal's `web/` before the
next refresh, or a refresh undoes them (`tests/test_artifact_gaps.py` or
`tests/test_notebook.py` then fails):

- `data.mjs`: `decode` reads the byte that marks an entry that is not
  finite, and `bindings` leaves out what is not finite and says so.
- `repl.mjs`: reads an exported tensor with `decode`; `&k=` (`openExported`);
  `#live=` (`live.mjs`).
- `plots.mjs`: the "from outside" view of a volume (`orbit.mjs`).
- `index.html`: the link to the notebooks, the style of `canvas.orbit`, the
  style of `.tensor` (a long verdict wraps, it is not cut), and an empty icon.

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

Locally: `python -m http.server` at the top of the repository (the notebooks
read `courses/`), then `localhost:8000/examples/viewer/`.
