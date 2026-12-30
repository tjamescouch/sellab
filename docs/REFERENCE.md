# sellab — Technical & Command Reference

Complete documentation for `selplot`, the `sellab` interactive REPL, diagnostic views, multi-panel figure builder, data loaders, fixed-point hardware runs, caveats, and verification suites. See [`../README.md`](../README.md) for the quickstart and gallery overview, and [`../owl/product.md`](../owl/product.md) for the declarative specification.

---

## Two Packages, One Repo

- **`selplot`** — the library. Inspects a solved witness, decides what the picture is, and draws it.
- **`sellab`** — the REPL. A session layer over `sel.Program` that lets you redefine names, caches witnesses, and calls `selplot` when a solve lands.

`sel`'s syntax stays untouched: `sellab` is a tool over the language, not an extension of it.

---

## Rotating Bose-Einstein Condensate Hero

Load a larger physics model from `sel`'s examples: a rotating Bose-Einstein condensate relaxes into its vortex lattice — one core at the centre, seven in a ring. A vortex is a zero of $\psi$ with winding, and one at the centre plus seven on a ring of radius `2.3` is a single polynomial, `z^8 - 2.3^7 z`; seed its real and imaginary parts under the Gaussian and the first press lands in that basin on any machine:

```
sel> :load path/to/sel/examples/files/bec/bec.sel
sel> bec                       -- ~2 min: converged, 2.58654. The program
                               -- carries its own seed (the eight windings
                               -- are the zeros of z^8 - 2.3^7 z) and its
                               -- own restart chain, so one press certifies
sel> :plot u(x, y)^2 + v(x, y)^2 ; x=-6..6, y=-6..6
```

<img src="bec.png" width="560" alt="Rotating BEC density, one central vortex core and seven in a ring; the title carries the energy, the convergence verdict, and the constraint violation">

The title is the evidence: the energy, the solver's verdict, and the unit-norm constraint's violation. Every claim in this picture is pinned by `tests/test_hero.py`, which drives these exact lines through the REPL, re-measures the norm by trapezoid, and asserts the vortex cores. `:start` expressions are projected onto the unknown's own Chebyshev basis (degrees from the `via` line, domain from the integral), because zero is a saddle of that energy.

---

## `selplot` Architecture

```python
selplot.plot(w)                             # choose the picture
selplot.plot(w, "v")                        # choose the subject
selplot.plot(p, "g(r) / r", r=(0.02, 1))    # any SEL expression
selplot.describe(w)                         # what it chose, and why
```

Three stages, each testable on its own:

1. **inspect** the witness: what functions, arrays, and scalars it holds, their domains (read from the program, not guessed from shapes), and which one is the subject;
2. build a plain **plot spec** — a data object naming the plot kind, the sampled values, axes and title — with no matplotlib in sight;
3. **draw** the spec with matplotlib.

Choosing the subject: first a recurrence or a `where` function built on the unknown without derivatives, then the unknown itself. `p[t+1, i, d]` marks `t` as the path direction. Anything undrawable is skipped, loudly.

Evidence stays visible: every title carries the objective value and the convergence status, and `NOT converged` is unmissable. The verdict is stated in the witness's own units.

Sampling a solved field yourself? Pass `grid=True`: `w.fn("u", grid=True)(GX, GY)` evaluates a whole meshgrid in one call, `where`-helpers included. A Python loop over `w.fn("u")(x, y)` re-enters the runtime per point and is about 100x slower.

---

## `sellab` REPL & Session Semantics

- **Redefining a name replaces it.** The session keeps one definition per name and rebuilds the program; `sel` itself still rejects duplicate definitions, as it should.
- **A definition is free; typing its name solves it.** `area = @...` and `area via newton` only define; `area` alone solves and plots.
- **Witnesses are cached** until a definition they depend on changes.
- **Re-solves start cold**; `:warm` opts into warm starting (faster, but it can change which local minimum you reach — the choice is yours, stated).
- **`:refine [fit] [tol]`** checks whether the Chebyshev basis itself is fine enough: it re-solves on a ~1.5x finer basis (scaling `quad` to match) via `sel.Program.refine`, prints the per-level objective and solution move, and flags `NOT resolved` whenever the finer basis still moves the answer by `>= tol` (default `1e-4`).
- **`:follow fit a = -6 .. 4 (21)`** sweeps a defined constant with warm continuation — each step re-solves from the previous step's solution — and draws the curve over the swept value, converged points filled, NOT-converged ones open red, printing the solver/quadrature reason for any failed or uncertified step. `plot <expr>` at the end records any sel expression per step instead of the objective. Add `ref <expr>` for the curve the sweep should land on: it is drawn dashed and the largest gap is printed (`:follow fit a = 0 .. 2 (5) ref a^2 / 2`). The curve's minimum is marked — the number a sweep is usually run to find. (`Session.follow(target, name, values, expr=None, ref=None)` and `Session.refine(target, tol=1e-4)` from Python; `Session.run(name, start=...)` seeds a single solve explicitly; `Session.sample("f(x, y)", x=xs, y=ys)` evaluates any expression on a grid in one call.)
- **`:hold on`** overlays the next curves — `:plot expr ; v=a..b` and `:follow` results stack on one axes with a legend, matlab-style — until `:hold off`.
- **Every tensor the session produces is an artifact** you can walk: `:artifacts` lists them, `:step [name]` images the next (or named) one — scalars print, vectors draw as lines, matrices as heatmaps, rank-3 tensors as a CT-style multiplanar reformat (three orthogonal central slices) — and `:rotate` re-slices the current one, `:slice` scrolls through a volume one cut at a time: `:slice axis 2` cuts across another axis, `:slice across 1,1,0` across any direction. A solved function samples itself on its own domain, so what you step through is the graph, not the coefficients. Data handed to `Session(data=...)` or `:data` is in the walk too, scalars included.
- **Imaging controls**: `:wl center width` sets a shared window/level — greys clip outside it, so two images become comparable instead of each autoscaling its differences away — and `:cmap gray` (or any colormap) restyles heatmaps; index-drawn images keep square pixels. An imaging dataset can carry its own defaults: a loader registered with `display={"cmap": "gray"}` makes `:use ct` come up grey without being asked (an explicit `:cmap` of yours always wins).
- **Two curves, images or volumes, one window**: `:compare a ; b` draws both beside their difference, and prints the largest and RMS difference. Two volumes are drawn at the slice where they differ most; the numbers are over the whole of both. `a` and `b` are artifacts or sel expressions (`:compare recon ; truth`, `:compare x16 ; rosen(d)`). A side that is only `h.w` is the unknown `w` of the solve `h`, and the evidence says so: `h.w: w of the solve h`.
- **Five closer looks at an answer**, each also printed in words:
  - `:landscape fit` draws the objective around the solved point: a curve for one unknown, contours for two, and the two weakest directions for more (`along w[0], w[3]` picks coordinates, `; -1..2` the window). What breaks a constraint is shaded, equality constraints are followed, and an allowed point better than the answer is marked. "Converged" is a local claim; this is where you see whether it was the right valley. A witness that is a single number now draws this instead of printing it.
  - `:contour f(x, y) ; x=a..b, y=c..d` draws labelled isolines, with `arrows` for the gradient or `arrows [u, v]` for any vector field.
  - `:spectrum fit` shows the levels of a `via eigen` solve, or the curvature at any other answer, where a negative value is a saddle and the spread is the conditioning. `:spectrum A` takes any matrix.
  - `:resid fit` shows what a fit leaves over, as a distribution and in order, with outliers and any bias, beside its constraints' slack. `:hist expr` does the same for any values.
  - `:cloud s1, p2, d3` draws solved functions of three variables as 3D clouds: points drawn from the function squared, coloured by its sign. The [orbitals page](../examples/files/orbitals/README.md) shows one.
- **Figures of several panels, built a layer at a time.** `:panel title ; x label ; y label` starts a panel, `:add` puts a layer on it and `:figure` shows them side by side:

  ```
  :panel how far it bends ; load ; angle
  :add follow elastica lam=10.5..20 (10) plot abs(th(0.0))
  :figure
  ```

  A panel takes options after its two axis names, comma separated: `equal` (one unit of x as long as one of y, so a circle drawn as a `path` is round), `xlim=a..b`, `ylim=a..b`, `logx`, `logy`, `down` (y grows downward), `bare` (no axes) and `zoom=z` for a 3D panel:

  ```
  :panel the unit circle ; x ; y ; equal
  :add path cos(t), sin(t) ; t=0..6.2832
  :figure
  ```

  A layer is a `curve`, `fill`, `path`, `points`, `bars`, `image`, `lines` (isolines), `stream`, `arrows`, `surface`, `floor`, `zero` (the surface `f = 0`), `levels` (a `via eigen` spectrum) or a `follow` sweep. It is sampled when it is added, so two solves of one model can share a panel. The figure carries the evidence of every solve it used, and says so in red if one did not converge. Every picture on the [examples page](../examples/README.md) has its whole code under it, in one block to paste.
- **Trained weights by name**: `:data Wq=fit.attn0.Wq` gives a layer's tensor a plain name, so what a model does with it can be written in sel. A dotted name is such a path only here and as a whole side of `:compare`. Take this solve:

  ```math
  h = \arg\min_{w \in \mathbb{R}} (w - 3)^2
  ```

  ```
  h = @[w: R] (w - 3)^2
  ```

  `:data q = h.w` binds 3 and says `w of the solve h`. In an expression a dot is sel's contraction, so `h.w` at the prompt is h times w, 9.
- **A change is followed all the way down**: when a definition or a value changes, every solve that used it lapses, and so does every solve that used its answer or read a network it had trained. Whatever reads one next (an expression, a plot, a sweep, `:data`, `:compare`) solves it again first. If that fails, the reader gives the error and draws nothing, each time, until the solve succeeds. Tensors already in `:artifacts` or on the page of `:serve` stay there, marked `out of date`. Of two fits of one network, the prompt uses the one named last; naming the earlier one again brings its weights back, and solves it again if what it rested on has changed. When two networks are fitted on each other, the later solve moves what the earlier one was fitted to: whatever reads the earlier one says `a1 has refitted net since` until you name it again, which solves it once more from the networks as they now are. In the browser notebook a solve over a network that no fit above it has trained is refused, with the name of the network to fit first.
- **A curve keeps its coordinate**: `:plot foo` pairs a 1-D tensor with a companion `foo_x` tensor when the program defines one, and a `-- xaxis: E (keV)` comment in the paste names the axis — so a `picture` definition shows the right curve on a real axis, not an index.
- **Fixed-point hardware runs (`sellab[rtl]`)**: `:use <traces>` loads scaled, aligned `*_traces.npz` files written by [sel2rtl](https://github.com/tjamescouch/sel2rtl) with no dependency on `sel2rtl`. With the optional `sellab[rtl]` extra, `:fixed fn(d) Q8.16` compiles and runs directly from the prompt (verdict in the title, red on refusal; `:save name.v` keeps the module), and `:fixed fn(d) frac=12..28 (9) plot stall(x) ref ...` sweeps formats the way `:follow` sweeps constants.
- **Data loaders (`:use <name>`)**: binds a registered dataloader's dict — the data an example's driver would have built. The built-in loaders cover `sel`'s gallery (`:use` alone lists them; the file-backed ones want `SEL_REPO=/path/to/sel`), and `sellab.register_loader(name, fn)` adds your own: any callable returning `{name: value}`, where a key spelled `"start x"` sets `x`'s starting iterate instead of binding data.
- **Complete command list**: `:plot`, `:refine`, `:follow`, `:fixed`, `:hold`, `:artifacts`, `:step`, `:rotate`, `:slice`, `:wl`, `:compare`, `:landscape`, `:contour`, `:spectrum`, `:resid`, `:hist`, `:cloud`, `:panel`, `:add`, `:figure`, `:cmap`, `:load`, `:data`, `:use`, `:start`, `:save`, `:serve`, `:warm`, `:defs`, `:new`/`:reset`, `:dark`/`:light`, `:help`, `:q`/`:quit`/`:exit` (a strategy is just a line: `fit via adam(0.1, 500)`).

---

## Interactive Browser Gallery & Local Server

`examples/viewer/` is a `sel` REPL that solves in the tab on [sel2metal](https://github.com/tjamescouch/sel2metal)'s browser build — live at [https://tjamescouch.github.io/sellab/examples/viewer/](https://tjamescouch.github.io/sellab/examples/viewer/). Type `sel`, or pick an example, and every tensor it makes is listed and can be re-windowed, cut three ways, or read off as a curve. Examples carry a measured running time and report while they solve; the ones a browser cannot solve show the exported tensors instead. Locally: `python -m http.server` at the top of the repository, then open `http://localhost:8000/examples/viewer/`.

- **A volume from outside.** A rank-3 tensor has a "from outside" view beside its three cuts: each pixel is the entry furthest from zero along the line of sight. Drag it, or use the arrow keys; Home puts it back.
- **One tensor by address.** `?ex=<name>&k=<key>` opens an exported tensor of an example with nothing solved, for example `?ex=orbitals&k=p2.up`.
- **Notebooks.** `notebook.html` steps through the course labs' `figures.txt`, or a `.sel` file of yours, one editable cell at a time; "Play all" runs them in turn and Esc stops. A cell sees the cells above it as they are written now, so of two fits of one network it uses the one written last, where the prompt uses the one named last. "Copy link" gives an address that opens the same cells; nothing runs until asked. It solves with sel2metal, on the CPU or WebGPU as you choose, not with the solver that printed the labs, so a search can end in another valley. The labs about language models are not offered.
- **A session, live.** `:serve [port]` at the `sellab` prompt prints an address on this machine. The page there shows every tensor as the session makes it, `:new` empties it, and `:serve off` ends it. It listens on 127.0.0.1 only, needs the token in the address, and the page can look but not run anything. It needs a checkout of the repository, because the viewer is not in the installed package.

---

## What Is Built, and What Is Not

The first plan is finished: `describe`, `plot(w)` and expression plots, the REPL, and sweep and refinement plots (`:follow` and `:refine`). Two caveats remain:

- **The vortex caveat.** Its `where` block belongs to the helper `res`, not the selection, so `g` is not in any witness's scope. Define the profile in the session (`g(r) = r^2 + r (1 - r) v(r)`, over the published `v`) and then `:plot g(r) / r ; r=0.02..1`. Selections carrying their own `where` (`soapfilm`) need no such line.
- **Solver paths are not drawn.** `sel` does not record them yet.

---

## Gallery, Courses & Verification Suites

- **[`examples/`](../examples/README.md)**: replays every driverless `sel` example next to the author's hand-crafted figure (`examples/figures.txt`). CI replays the quick subset and holds every row's status, chosen target, picture kind, and figure to the committed manifest.
- **[`courses/`](../courses/README.md)**: graduate-level lab courses built around `sel` and its companion tools, starting with [Fixed-Point Hardware with SEL](../courses/fixed-point-hardware/README.md) ([Lab 00](../courses/fixed-point-hardware/lab00-rosenbrock/README.md)).
- **Tests (CI runs all suites against `sel`'s `main` on every push)**:
  - `tests/test_figure.py` — `:panel`, `:add`, `:figure` layering and data-fit spellings
  - `tests/test_hero.py` — front-page BEC transcript, unit-norm trapezoid check, and vortex cores
  - `tests/test_dark.py` — all four `:dark` recipes (`examples/dark.py`)
  - `tests/test_repl.py` — soap-film transcripts, multi-line pastes, and comments
  - `tests/test_out_of_date.py` — after a change every reader answers as a fresh session does, or refuses
  - `tests/test_review.py` — dependency invalidation on redefinition and honest fixed-budget verdicts
  - `tests/test_session.py` — session parity with one-shot `sel.Program` and fault tolerance on typos
  - `tests/test_views.py` — `:landscape`, `:contour`, `:spectrum`, `:resid`, and `:cloud` numerical verification

```sh
python -m venv .venv && .venv/bin/pip install -e '.[dev]'
.venv/bin/pip install -e path/to/sel     # the dev checkout wins over PyPI's sel
.venv/bin/python -m pytest
```
