# tunneling

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/tunneling/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/tunneling/tunneling.png" width="440"> |

*default chose `w0` -- 'v0' is the only drawable value in the witness*  
*argmin w0: objective 0.900407 via newton, converged, violation 3.6e-13*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

w1 over a: 9 of 9 converged

<img src="view-0.png" width="640">

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- quantum tunnelling in a double well: V = (x^2 - a^2)^2 / 8, two wells
-- at +-a. The ground state w0 is even, the first excited state w1 odd;
-- their splitting E1 - E0 falls like exp(-2 a^3/3) as the wells separate.
a = 2.0
Vw(x) = (x^2 - a^2)^2 / 8
dpsi(u) = \x. '[x] u(x)

-- parity-pure starting sketches: a Gaussian in each well, added / subtracted
gs(x)  = exp(-a x^2 / 2)
sw0(x) = gs(x - a) + gs(x + a)
sw1(x) = gs(x - a) - gs(x + a)

w0 = @[v0: R -> R]
  int[x: -6..6] (0.5 dpsi(v0)(x)^2 + Vw(x) v0(x)^2)
  st int[x: -6..6] v0(x)^2 = 1
w0 via newton disc v0: cheb(96) quad 128 start v0: sw0

w1 = @[v1: R -> R]
  int[x: -6..6] (0.5 dpsi(v1)(x)^2 + Vw(x) v1(x)^2)
  st int[x: -6..6] v1(x)^2 = 1,
     int[x: -6..6] v1(x) v0(x) = 0
w1 via newton disc v1: cheb(96) quad 128 start v1: sw1

-- Herring's boundary-flux formula, one expression over the two solved
-- states: the splitting read where the wavefunctions cross the barrier,
-- not by subtracting two energies that agree to fifteen digits
split = v0(0.0) * dpsi(v1)(0.0) / (2 * int[x: 0.0..6.0] v0(x) v1(x))

-- the protection the formula leans on, measured: +1 for a pure even
-- state, -1 for a pure odd one
parity0 = int[x: -6..6] v0(x) v0(0 - x)
parity1 = int[x: -6..6] v1(x) v1(0 - x)

-- plotting code follows
:panel the splitting, read off the two states ; well half-separation a ; E1 - E0 ; logy
:add follow w1 a=1..4 (9) plot abs(split)
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=tunneling)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`w0.v0`** -- w0.v0  [solve w0]: 601 points

<img src="artifact-0-w0.v0.png" width="560">

**`w1.v1`** -- w1.v1  [solve w1]: 601 points

<img src="artifact-1-w1.v1.png" width="560">

