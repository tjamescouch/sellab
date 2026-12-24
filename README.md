# sellab

A REPL for [sel](https://github.com/tjamescouch/sel) where the pictures
show up with minimal effort: type a selection, type its name, see the
matplotlib figure.

**See it without installing anything: [the interactive gallery](https://tjamescouch.github.io/sellab/examples/viewer/)**
— a sel REPL in the browser: type sel and it is solved in the tab, and
every example from sel's front page is there to run or to look at.

Two packages, one repo:

- **selplot** — the library. Inspects a solved witness, decides what the
  picture is, and draws it.
- **sellab** — the REPL. A session layer over `sel.Program` that lets
  you redefine names, caches witnesses, and calls selplot when a solve
  lands.

sel's syntax stays untouched: sellab is a tool over the language, not an
extension of it.

Paste four lines after a plain `pip install sellab` -- no `sel` checkout
needed -- and a minimal-surface soap film relaxes across a wavy wire
frame:

```
sel> a = 0.4
sel> area = @[v: (R, R) -> R] int[x: 0..1, y: 0..1] sqrt(1 + dx(u)(x, y)^2 + dy(u)(x, y)^2)
  ...   where u(x, y) = a sin(2 pi x) (1 - y) + x (1 - x) y (1 - y) v(x, y)
sel> area via lbfgs(100) >> newton disc v: cheb(14, 12)
sel> area                      -- converged, 1.16242; 3D surface opens
```

```math
\mathrm{area}=\arg\min_{v}\ \int_0^1\!\!\int_0^1\sqrt{1+u_x^2+u_y^2}\ dx\,dy,\qquad u(x,y)=a\sin(2\pi x)(1-y)+x(1-x)\,y(1-y)\,v(x,y)
```

Or load a larger physics model from `sel`'s examples:
a rotating Bose-Einstein condensate relaxes into its vortex lattice --
one core at the centre, seven in a ring. A vortex is a zero of psi with
winding, and one at the centre plus seven on a ring of radius 2.3 is a
single polynomial, `z^8 - 2.3^7 z`; seed its real and imaginary parts
under the Gaussian and the first press lands in that basin on any
machine:

```
sel> :load path/to/sel/examples/files/bec/bec.sel
sel> bec                       -- ~2 min: converged, 2.58654. The program
                               -- carries its own seed (the eight windings
                               -- are the zeros of z^8 - 2.3^7 z) and its
                               -- own restart chain, so one press certifies
sel> :plot u(x, y)^2 + v(x, y)^2 ; x=-6..6, y=-6..6
```

<img src="docs/bec.png" width="560" alt="Rotating BEC density, one central vortex core and seven in a ring; the title carries the energy, the convergence verdict, and the constraint violation">

The title is the evidence: the energy, the solver's verdict, and the
unit-norm constraint's violation. Every claim in this picture is pinned
by `tests/test_hero.py`, which drives these exact lines through the
REPL, re-measures the norm by trapezoid, and asserts the vortex cores.

In the dark (`:dark`, then `:cmap magma` or any other), one command each,
no matplotlib code; the recipes are in [examples/dark.py](examples/dark.py):

| | |
| --- | --- |
| <img src="docs/dark/landscape.png" alt="Three wells; the answer sits in the deepest, and nothing in the window is lower"> `:landscape well ; -3..3, -3..3` | <img src="docs/dark/contour.png" alt="Isolines of the same potential with gradient arrows"> `:contour V(x, y) ; x=-3..3, y=-3..3 arrows` |
| <img src="docs/dark/spectrum.png" alt="Sixteen eigenvalues of a coupled ring, two of them negative"> `:spectrum K` | <img src="docs/dark/resid.png" alt="Residuals of a one-mode fit to a two-mode chirp, in order and as a histogram"> `:resid chirp` |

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

Sampling a solved field yourself? Pass `grid=True`: `w.fn("u",
grid=True)(GX, GY)` evaluates a whole meshgrid in one call,
where-helpers included. A Python loop over `w.fn("u")(x, y)` re-enters
the runtime per point and is about 100x slower.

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
- **`:refine [fit] [tol]`** checks whether the Chebyshev basis itself is
  fine enough: it re-solves on a ~1.5x finer basis (scaling `quad` to
  match) via `sel.Program.refine`, prints the per-level objective and
  solution move, and flags `NOT resolved` whenever the finer basis still
  moves the answer by `>= tol` (default `1e-4`).
- **`:follow fit a = -6 .. 4 (21)`** sweeps a defined constant with
  warm continuation -- each step re-solves from the previous step's
  solution -- and draws the curve over the swept value, converged
  points filled, NOT-converged ones open red, printing the solver/quadrature
  reason for any failed or uncertified step. `plot <expr>` at the
  end records any sel expression per step instead of the objective.
  Add `ref <expr>` for the curve the sweep should land on: it is drawn
  dashed and the largest gap is printed
  (`:follow fit a = 0 .. 2 (5) ref a^2 / 2`).
  The curve's minimum is marked — the number a sweep is usually run
  to find. (`Session.follow(target, name, values, expr=None, ref=None)` and
  `Session.refine(target, tol=1e-4)` from Python; `Session.run(name, start=...)`
  seeds a single solve explicitly; `Session.sample("f(x, y)", x=xs, y=ys)`
  evaluates any expression on a grid in one call.)
- **`:hold on`** overlays the next curves — `:plot expr ; v=a..b` and
  `:follow` results stack on one axes with a legend, matlab-style —
  until `:hold off`.
- **Every tensor the session produces is an artifact** you can walk:
  `:artifacts` lists them, `:step [name]` images the next (or named)
  one — scalars print, vectors draw as lines, matrices as heatmaps,
  rank-3 tensors as a CT-style multiplanar reformat (three orthogonal
  central slices) — and `:rotate` re-slices the current one, `:slice`
  scrolls through a volume one cut at a time. A solved function samples
  itself on its own domain, so what you step through is the graph, not
  the coefficients. Data handed to `Session(data=...)` or `:data` is in
  the walk too, scalars included.
- **Imaging controls**: `:wl center width` sets a shared window/level —
  greys clip outside it, so two images become comparable instead of each
  autoscaling its differences away — and `:cmap gray` (or any
  colormap) restyles heatmaps; index-drawn images keep square pixels.
  An imaging dataset can carry its own defaults: a loader registered
  with `display={"cmap": "gray"}` makes `:use ct` come up grey without
  being asked (an explicit `:cmap` of yours always wins).
- **Two curves or two images, one window**: `:compare a ; b` draws both
  curves or both matrices beside their difference, and prints the largest
  and RMS difference. `a` and `b` are artifacts or sel expressions
  (`:compare recon ; truth`, `:compare x16 ; rosen(d)`).
- **Five closer looks at an answer**, each also printed in words:
  - `:landscape fit` draws the objective around the solved point: a curve for
    one unknown, contours for two, and the two weakest directions for more
    (`along w[0], w[3]` picks coordinates, `; -1..2` the window). What breaks a
    constraint is shaded, equality constraints are followed, and an allowed
    point better than the answer is marked. "Converged" is a local claim; this
    is where you see whether it was the right valley. A witness that is a
    single number now draws this instead of printing it.
  - `:contour f(x, y) ; x=a..b, y=c..d` draws labelled isolines, with
    `arrows` for the gradient or `arrows [u, v]` for any vector field.
  - `:spectrum fit` shows the levels of a `via eigen` solve, or the curvature
    at any other answer, where a negative value is a saddle and the spread is
    the conditioning. `:spectrum A` takes any matrix.
  - `:resid fit` shows what a fit leaves over, as a distribution and in
    order, with outliers and any bias, beside its constraints' slack.
    `:hist expr` does the same for any values.
  - `:cloud s1, p2, d3` draws solved functions of three variables as 3D clouds:
    points drawn from the function squared, coloured by its sign. The
    [orbitals page](examples/files/orbitals/README.md) shows one.
- **Figures of several panels, built a layer at a time.** `:panel title ;
  x label ; y label` starts a panel, `:add` puts a layer on it and `:figure`
  shows them side by side:

  ```
  :panel how far it bends ; load ; angle
  :add follow elastica lam=10.5..20 (10) plot abs(th(0.0))
  :figure
  ```

  A panel takes options after its two axis names, comma separated: `equal`
  (one unit of x as long as one of y, so a circle drawn as a `path` is
  round), `xlim=a..b`, `ylim=a..b`, `logx`, `logy`, `down` (y grows
  downward), `bare` (no axes) and `zoom=z` for a 3D panel:

  ```
  :panel the unit circle ; x ; y ; equal
  :add path cos(t), sin(t) ; t=0..6.2832
  :figure
  ```

  A layer is a `curve`, `fill`, `path`, `points`, `bars`, `image`, `lines`
  (isolines), `stream`, `arrows`, `surface`, `floor`, `zero` (the surface
  f = 0), `levels` (a `via eigen` spectrum) or a `follow` sweep. It is sampled
  when it is added, so two solves of one model can share a panel. The figure
  carries the evidence of every solve it used, and says so in red if one did
  not converge. Every picture on the [examples page](examples/README.md) has
  its whole code under it, in one block to paste.
- **Fitting to data you hand in.** Arrays given to `Session(data=...)` or
  `:data` are names in the program. A fit over them can be written as an
  expectation over a dataset, or directly on the arrays; all four of these
  are the same least-squares line:

  ```
  D = data(X, Y)
  fit = @[w: R, b: R] E[(x, y) ~ D] (w * x + b - y)^2
  fit = @[w: R, b: R] E[(x, y) ~ data(X, Y)] (w * x + b - y)^2
  fit = @[w: R, b: R] +[i] (w * X[i] + b - Y[i])^2
  fit = @[w: R, b: R] mean((w * X + b - Y)^2)
  ```

  ```math
  \mathrm{fit}=\arg\min_{w,\,b\,\in\mathbb R}\ \frac1n\sum_i\big(w\,X_i+b-Y_i\big)^2\qquad\text{(the third line is the sum, without the } \tfrac1n\text{: the same minimiser)}
  ```

- **Trained weights by name**: `:data Wq=fit.attn0.Wq` gives a layer's tensor
  a plain name, so what a model does with it can be written in sel.
- **A curve keeps its coordinate**: `:plot foo` pairs a 1-D tensor with
  a companion `foo_x` tensor when the program defines one, and a
  `-- xaxis: E (keV)` comment in the paste names the axis — so a
  `picture` definition shows the right curve on a real axis, not an
  index.
- **Fixed-point hardware runs (`sellab[rtl]`)**: `:use <traces>` loads scaled,
  aligned `*_traces.npz` files written by [sel2rtl](https://github.com/tjamescouch/sel2rtl)
  with no dependency on `sel2rtl`. With the optional `sellab[rtl]` extra,
  `:fixed fn(d) Q8.16` compiles and runs directly from the prompt (verdict in
  the title, red on refusal), and `:fixed fn(d) frac=12..28 (9) plot stall(x)
  ref ...` sweeps formats the way `:follow` sweeps constants.
- Commands: `:plot`, `:refine`, `:follow`, `:fixed`, `:hold`, `:artifacts`, `:step`, `:rotate`, `:slice`, `:wl`, `:compare`, `:landscape`, `:contour`, `:spectrum`, `:resid`, `:hist`, `:cloud`, `:panel`, `:add`, `:figure`, `:cmap`, `:load`, `:data`, `:use`, `:start`, `:save`, `:warm`, `:defs`, `:new`/`:reset`, `:dark`/`:light`, `:help`, `:q`/`:quit`/`:exit` (a strategy is just a line: `fit via adam(0.1, 500)`).
- **The gallery is interactive — [live on GitHub Pages](https://tjamescouch.github.io/sellab/examples/viewer/)**:
  `examples/viewer/` is a sel REPL that solves in the tab, on
  [sel2metal](https://github.com/tjamescouch/sel2metal)'s browser build:
  type sel, or pick an example, and every tensor it makes is listed and
  can be re-windowed, cut three ways or read off as a curve. Examples
  carry a measured running time and report while they solve; the ones a
  browser cannot solve show the tensors exported here instead. (Locally:
  `python -m http.server` in `examples/`, open `localhost:8000/viewer/`.)
- `:use <name>` binds a registered dataloader's dict -- the data an
  example's driver would have built. The built-in loaders cover sel's
  gallery (`:use` alone lists them; the file-backed ones want
  `SEL_REPO=/path/to/sel`), and `sellab.register_loader(name, fn)` adds
  your own: any callable returning `{name: value}`, where a key spelled
  `"start x"` sets x's starting iterate instead of binding data.

## What is built, and what is not

The first plan is finished: `describe`, `plot(w)` and expression plots,
the REPL, and sweep and refinement plots (`:follow` and `:refine`). Two
things it left:

- **The vortex caveat.** Its `where` block belongs to the helper `res`,
  not the selection, so `g` is not in any witness's scope. You define the
  profile in the session (`g(r) = r^2 + r (1 - r) v(r)`, over the
  published `v`) and then `:plot g(r) / r ; r=0.02..1`. Selections
  carrying their own `where` (soapfilm) need no such line.
- **Solver paths are not drawn.** sel does not record them yet.

## Try it

```sh
pip install sellab                  # from PyPI, sel comes with it
pip install 'sellab[data]'          # optional: pandas + Pillow for csv() and images()
pip install 'sellab[rtl]'           # optional: sel2rtl for :fixed builds and sweeps
sellab                              # or: python -m sellab  (--help, --version)
```

Paste the four-line soap film at the top of this page directly into
`sel>`, then redefine `a = 0.6`, type `area` to re-solve, and run
`:refine` to check basis resolution (`cheb(14, 12)` vs. `cheb(22, 20)`).

Or from a checkout alongside `sel`:

```sh
python -m venv .venv
.venv/bin/pip install -e '.[dev]' -e path/to/sel
.venv/bin/python -m sellab          # or: .venv/bin/sellab
```

```
sel> :load path/to/sel/examples/files/soapfilm/soapfilm.sel
sel> area                      -- solves, figure appears
sel> a = 0.6                   -- redefine the wire amplitude
sel> area                      -- re-solves, the new film appears
sel> :save film.png
```

The BEC on the front page runs the same way; `:start` expressions are
projected onto the unknown's own Chebyshev basis (degrees from the via
line, domain from the integral), because zero is a saddle of that
energy.

## The examples, drawn in sellab

[examples/](examples/README.md) follows sel's examples page -- its
subject sections, in the same order -- and replays every entry that has a program to
draw with no Python driver (sel's benchmark is a timing table, so it has
no row here): each bare `.sel` is solved in a session and drawn there, next to
the figure the example's author crafted by hand. **The gap between the
two columns is the score.** Most pictures take a few lines of `:panel`
and `:add`, kept in `examples/figures.txt` and shown under each one; the
picture the defaults choose with no lines at all is on the example's own
page. Examples that cannot run without their driver say so in their
rows. CI replays the quick subset and holds every row's status, chosen
target, picture kind and figure to the committed manifest.

## Courses

[courses/](courses/README.md) holds graduate-level lab courses built around
sel and its companion tools — each course is a directory of standalone labs
with instructor guides, pinned driver scripts, and classroom handouts.
First up: [Fixed-Point Hardware with SEL](courses/fixed-point-hardware/README.md),
starting with [Lab 00: one program, ten word formats](courses/fixed-point-hardware/lab00-rosenbrock/README.md).

## What is checked

Every behavior this page claims has a test with its name on it:

- `:panel`, `:add` and `:figure` draw what they say, from the latest solve:
  `tests/test_figure.py`;
- the front-page transcript, norm and vortex cores: `tests/test_hero.py`;
- pasting a whole `.sel` file builds the same session as `:load`,
  comments included: `tests/test_repl.py`;
- redefine a dependency and every downstream solve follows -- no stale
  answers, no lost publications: `tests/test_review.py`;
- equivalent sessions agree with one-shot `sel.Program` runs, and a
  typo never costs you your witnesses: `tests/test_session.py`;
- the closer looks draw what they say: better points, followed constraints,
  gradients, curvature signs, energy levels and outliers are each compared
  with numbers worked out separately: `tests/test_views.py`;
- fixed-budget solvers say "no convergence verdict", never "converged":
  `tests/test_review.py`.

CI runs all of it against sel's main on every push.

## Development

```sh
python -m venv .venv && .venv/bin/pip install -e '.[dev]'
.venv/bin/pip install -e path/to/sel     # the dev checkout wins over PyPI's sel
.venv/bin/python -m pytest
```
