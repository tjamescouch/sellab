# Implementation notes

Findings from probing sel at HEAD (2026-12-16), so describe/plot build
on verified API, not on hope. Each line was exercised in a live session.

## What a witness exposes

- `w.values` — dict of the selection's unknowns only (`{"v": ...}`);
  where-helpers are not in it.
- `w.fn(name)` — evaluates ANY name visible to the selection over the
  solved unknown, where-helpers included: for soapfilm-shaped programs
  `w.fn("u")` is the surface the gallery draws. This is the subject
  lookup for describe. Signature `(name, grid=False)`.
- **Always pass `grid=True` to sample a field** — `w.fn("u",
  grid=True)(GX, GY)` takes meshgrid arrays and evaluates the whole
  grid in one traced call, where-helpers included. A Python loop over
  `w.fn("u")(x, y)` re-enters the runtime per point and is ~100x
  slower (a field report measured 115 s for a 36x36 loop vs 7.7 s for
  three full 80x80 solves through `grid=True`). Pointwise is for a
  point, grid is for a picture.
- `w["v"]` — a BoundFn wrapping the solved function; `.fn` is the
  inner ChebFn with `.a`, `.b` (1D domain) and `.slot`; coefficients at
  `.coefficients`. 2D unknowns wrap ChebNFn with `.domains`.
- Evidence fields: `w.objective`, `w.converged`, `w.violation`,
  `w.method`, `w.iterations`, `w.grad_norm`, `w.label`, `w.kind`
  (argmin/argmax), `w.note` / `w.reason` on failure.
- `p.selections()` — names of the program's selections.
- `p.eval("any sel expression")` — evaluates with published solutions
  visible: the expression-plot path (`g(r) / r`). One parse+eval per
  call; fine for a few hundred samples, revisit if slow.
- `p.fn(name)` — program-scope names only (not where-helpers).

## Subject choice (confirmed shape)

Where-helpers built on the unknown are not published and not in
w.values, but w.fn reaches them. So describe's order stands: a
where-function on the unknown without derivatives first, then the
unknown itself. The where-defs' names come from the selection's AST
(p.stmts), not from the witness.

## The st chaining fix

sellab's session model (later lines see earlier solutions) depends on
sel >= the commit fixing free_names: published solutions are values
inside `st`, never for-all variables. Regression tests live in sel's
tests/test_schrodinger.py.

## The dataloader registry (`:use`)

A gallery fence that starts with `:use <name>` binds that example's data
through `sellab/_data.py` before the program defines -- the same dict the
example's `run.py` would have passed as `data=`. Each built-in loader
restates the driver's recipe or imports the example's own `reference.py`
(the single source of the recipe); file-backed loaders find the sel
checkout via `$SEL_REPO`. A loader key spelled `"start p"` becomes a
starting iterate, which is how swarm's straight-line seed travels with
its data. Register your own with `sellab.register_loader(name, fn)`.

## Default pictures for plane paths and 3-variable functions

The kind-chooser gained two rules. An array shaped [M, 2] (M >= 3) is
points in the plane and draws as the path through them with equal
aspect -- a tsp tour, an lqr phase trajectory -- not as a 2-column
heatmap. [K, T, 2] or [T, N, 2] draws as a fan of paths, the longer
leading axis taken as time (geodesic's fan, swarm's trajectories). A
function of three variables draws the heatmap of its mid-slice: the
first two domains sampled, the third held at its midpoint (trefoil,
orbitals, maxwell). Both are pinned in test_describe.py on live solves.

## The picture convention (inline sel)

James's final ruling: no plots.json -- presentation lives in the
program. A definition named `picture` (plain sel, not a selection,
usually built on published solutions) names what to draw. The REPL's
show() prefers it after any solve, with the witness's evidence wrapped
into the title and the NOT CONVERGED stamp still applied; run_one
detects it and the row says "the program defines its own picture". A
program whose only targets are iterate families (grpo) still draws:
the picture is evaluated and the row says no verdict was available.
The :plot eval branch (any array-valued sel expression draws) is what
makes the convention one line of machinery.

## Per-example presentation is inline sel

(Superseded: examples/plots.json was removed in 92654d6; presentation
lives in each program's `picture` definition -- see "The picture
convention (inline sel)" above. The :plot expression branch it
motivated stays: any sel expression that evaluates to an array draws
directly, V[3500] a heatmap, an [M, 2] value the path through its
points.)

## follow: warm continuation along a parameter (sellab review, top of build order)

The research sessions' verdict was that both useful results came from
sweeping a parameter and comparing against a reference, and that
sellab had no first-class way to do it: `p.sweep` starts cold (3.6 s
a value on the blow-up landscape) and `Session.run` took no start, so
warm continuation meant reaching past the session to `program.run`
and losing the cache.

Three pieces, each small because the session model already carried
the weight:

- `Session.run(name, start=...)` -- an explicit start forces a fresh
  solve seeded by it, THROUGH the cache and invalidation, winning
  over :start/:warm seeds for the names it covers.
- `Session.follow(target, name, values, expr=None)` -- redefine the
  constant (or data symbol) per value, re-solve warm from the
  previous step's solution, keep every witness and verdict. The
  session's own invalidation re-solves dependents; the session is
  left at the last value. 1.13 s a value on the same landscape.
- `:follow fit a = -6 .. 4 (21) [plot expr]` -- the REPL form, with
  its own plot: the curve over the swept value, converged points
  filled, NOT-converged ones open red and said in the title. `plot
  expr` records any sel expression per step instead of the objective
  (the reference-overlay hook).

Also from that review: failures were too quiet. A failed or dropped
:start is now SAID at the solve that runs from the default start
(session.notes, drained by the REPL), not just at the line that set
it.

The review's bigger-picture point stands and is recorded here on
purpose: the gallery score (default picture vs handcrafted) optimises
for demos; follow is the first feature aimed squarely at sellab as a
research instrument. More of that axis: overlays of several follows,
and a reference curve drawn into the follow plot itself.

## score what is drawn, not that it drew (2026-12-18, gallery review)

The gallery review's finding: "57 of 59 draw" flattered the chooser --
in the three pages opened, the default drew the ansatz helper (blowup's
v(y) wiggle, h2plus's basis surface), not the quantity the example is
about. Three changes:

- six sel examples (hydrogen, qbounce, aufbau, h2plus, blowup, xray)
  gained `picture` definitions -- the program's own statement of the
  quantity, the mechanism vortex already used. 15 of 57 rows now draw
  the author's quantity; the top page reports that number next to the
  flattering one, and closing the rest is ongoing.
- selplot's heatmap aspect was backwards (auto for index-drawn, equal
  for extents); now index-drawn pixels are square, extents stay auto.
- dataloaders carry display hints: register("ct", fn,
  display={"cmap": "gray"}) makes `:use ct` come up grey, unasked; an
  explicit :cmap wins.

## imaging controls (2026-12-18, artifacts review on a real CT set)

The first field report on the artifact walk (sinograms, a rank-4
scanner tensor, a 16-slice volume) said rank-dispatch and provenance
work, and named what a radiologist's eye misses:

- `:wl center width` — window/level. Autoscale hid a beam-hardening
  band the reviewer only saw after windowing by hand; a shared window
  is also the only honest way to compare two reconstructions.
- `:cmap gray` — viridis is right for a matrix, wrong for a CT slice.
- equal aspect for index-drawn images (the round phantom drew as an
  oval); domain-extent images keep auto since their units differ.
- `:slice [i|+|-|off]` — scroll a volume cut by cut; off returns to
  the MPR.
- bugs: `Session(data=...)` now registers artifacts (only `set_data`
  did), and scalar data joins the walk as the README promised.

Named next steps from the same review, not yet done: a side-by-side or
difference view for two images (the beam-hardening pair wanted it;
`:hold` only stacks curves), per-axis slice scrolling beyond the
through-plane axis, oblique cuts.

Update 2026-12-18 (same day): per-axis scrolling exists in the browser
now -- the interactive gallery (below) gives all three cuts of a volume
their own slider. The terminal `:slice` stays through-plane-only; the
side-by-side/difference view and oblique cuts remain open in both.

## the interactive gallery (2026-12-18, "do the plotting ourselves")

James: a non-matplotlib front end would unlock a lot -- build it. v1
shipped: `sellab._export.export_walk` writes each gallery row's artifact
walk as data (`files/<name>/data/`: float32 binaries, volumes quantized
to uint8 against a recorded range, one index.json), run_one exports it
alongside the renders, and `examples/viewer/index.html` is one
dependency-free page -- hand-rolled canvas: curves with real axes and
`picture_x`, images with live window/level and palette toggle, volumes
as three MPR cuts each with its own slider. Honesty carried over: the
default view is the program's `picture` (index.json names it), the
evidence line heads the page, deep links `?ex=name&k=key`. Export caps:
walk cap 8 (same as renders), 4 MB/row budget, volumes strided to 64
per axis. Open next tier: a Three.js orbit view (slice planes in a box)
once the 2-D tiers prove out; a `:serve` command pushing a live session
to the same page over a websocket; the multi-target replay could ride
the same index.json.

## artifacts, :step/:rotate, :hold, sample (2026-12-18, research review round 2)

The round-2 review's verdict: good session layer, "I still don't use the
pictures" (three sessions of hand-drawn matplotlib), sweeps cold, s.eval
called 600 times for a curve. Built in response:

- `Session.sample(expr, **axes)` -- grid evaluation in one call (vmap
  under the hood), solving whatever the expression reads first.
- `:hold on/off` -- matlab's hold; expr plots and follow curves overlay
  with a legend. The reviewer's "states overlaid" figure is now two
  `:plot` lines.
- `:follow` marks the curve's minimum (the H2+ bond point was exactly
  this); dogfood: the 14-point H2+ curve, 14/14 converged, 2.1 s/value
  warm vs 14.2 cold (6.7x).
- One artifact collection per session (`session.artifacts`): every
  solved unknown (keyed label.unknown) and every non-scalar data bind.
  `:artifacts` lists, `:step` walks, `:rotate` re-slices. Imaging is
  polymorphic by rank (print / line / heatmap / MPR of the last three
  axes at central leading indices). A solved function samples itself on
  its own domain (ChebFn [a,b], ChebNFn domains) -- the graph, not the
  coefficients; past rank 3 the coefficients are shown and labeled.

Named next steps, not built: per-slice stepping INSIDE a volume (a true
CT scroll), oblique MPR (actual rotation, not axis permutation),
overlaying a reference curve in a follow plot, and deriving the witness
boolean from the resolution notes (a sel-side change; the review is
right that the notes outrank the flag).
