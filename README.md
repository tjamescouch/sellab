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
- Commands: `:plot`, `:load`, `:data`, `:start`, `:save`, `:warm` (a strategy is just a line: `fit via adam(0.1, 500)`).

## Build order

1. ~~Fix the `st` chaining bug in sel and add a schrodinger test.~~
   (landed in sel)
2. ~~`describe`~~ (first slice: function unknowns, where-helpers,
   arrays; more gallery subjects join as groups come up).
3. ~~`plot(w)` and expression plots.~~ The vortex caveat: its `where`
   block belongs to the helper `res`, not the selection, so `g` is not
   in any witness's scope — you define the profile in the session
   (`g(r) = r^2 + r (1 - r) v(r)`, over the published `v`) and then
   `:plot g(r) / r ; r=0.02..1`. Selections carrying their own `where`
   (soapfilm) need no such line.
4. ~~The REPL.~~ Load soapfilm, change `a`, the new film appears; new
   definitions and via lines bind into the live program, so published
   solutions stay visible and nothing re-solves unless a dependency
   actually changed.
5. Sweep and refinement plots. Solver paths last — sel does not record
   them yet.

## Try it

```sh
python -m venv .venv
.venv/bin/pip install -e '.[dev]' -e path/to/sel
.venv/bin/python -m sellab          # or: .venv/bin/sellab
```

```
sel> :load path/to/sel/examples/soapfilm/soapfilm.sel
sel> area                      -- solves, figure appears
sel> a = 0.6                   -- redefine the wire amplitude
sel> area                      -- re-solves, the new film appears
sel> :save film.png
```

Or a rotating Bose-Einstein condensate, inline -- the vortex lattice
nucleates on its own, and the `:start` expressions are projected onto
the unknown's own Chebyshev basis (degrees from the via line, domain
from the integral), because zero is a saddle of this energy:

```
sel> :data omega=0.88
sel> :data g=80.0
sel> :load path/to/sel/examples/bec/bec.sel
sel> :start u = 0.4 * exp(-(x^2 + y^2) / 3.5) * (1 + 0.15 * x - 0.10 * y^2)
sel> :start v = 0.4 * exp(-(x^2 + y^2) / 3.5) * (0.20 * y + 0.10 * (x^2 - y^2))
sel> bec                       -- ~10 s
sel> :plot u(x, y)^2 + v(x, y)^2 ; x=-3.5..3.5, y=-3.5..3.5
```

## Development

```sh
python -m venv .venv && .venv/bin/pip install -e '.[dev]'
.venv/bin/pip install -e path/to/sel     # sel is not on PyPI yet
.venv/bin/python -m pytest
```
