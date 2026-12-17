# sellab

A REPL for [sel](https://github.com/tjamescouch/sel) where the pictures
show up with minimal effort: type a selection, type its name, see the
matplotlib figure.

Two packages, one repo:

- **selplot** — the library. Inspects a solved witness, decides what the
  picture is, and draws it.
- **sellab** — the REPL. A session layer over `sel.Program` that lets
  you redefine names, caches witnesses, and calls selplot when a solve
  lands.

sel's syntax stays untouched: sellab is a tool over the language, not an
extension of it.

## selplot

```python
selplot.plot(w)                             # choose the picture
selplot.plot(w, "v")                        # choose the subject
selplot.plot(p, "g(r) / r", r=(0.02, 1))    # any SEL expression
selplot.describe(w)                         # what it chose, and why
```

Three stages, each testable on its own:

1. **inspect** the witness: what functions, arrays, and scalars it
   holds, their domains (read from the program, not guessed from
   shapes), and which one is the subject;
2. build a plain **plot spec** — a data object naming the plot kind,
   the sampled values, axes and title — with no matplotlib in sight;
3. **draw** the spec with matplotlib.

Choosing the subject: first a recurrence or a `where` function built on
the unknown without derivatives, then the unknown itself. `p[t+1, i, d]`
marks `t` as the path direction. Anything undrawable is skipped, loudly.

Evidence stays visible: every title carries the objective value and the
convergence status, and NOT converged is unmissable. The verdict is
stated in the witness's own units.

## sellab (the REPL)

- **Redefining a name replaces it.** The session keeps one definition
  per name and rebuilds the program; sel itself still rejects duplicate
  definitions, as it should.
- **A definition is free; typing its name solves it.** `area = @...`
  and `area via newton` only define; `area` alone solves and plots.
- **Witnesses are cached** until a definition they depend on changes.
- **Re-solves start cold**; `:warm` opts into warm starting (faster,
  but it can change which local minimum you reach — the choice is
  yours, stated).
- Commands: `:plot`, `:load`, `:data`, `:via`, `:save`, `:warm`.

## Build order

1. ~~Fix the `st` chaining bug in sel and add a schrodinger test.~~
   (landed in sel)
2. `describe`, with expected subjects for the gallery examples as tests.
3. `plot(w)`, then expression plots. Done when vortex's swirl profile
   takes one line.
4. The REPL. Done when you can load soapfilm, change `a`, and see the
   new film.
5. Sweep and refinement plots. Solver paths last — sel does not record
   them yet.

## Development

```sh
python -m venv .venv && .venv/bin/pip install -e '.[dev]'
.venv/bin/pip install -e path/to/sel     # sel is not on PyPI yet
.venv/bin/python -m pytest
```
