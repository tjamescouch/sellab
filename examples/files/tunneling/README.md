# tunneling

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/tunneling/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/tunneling/tunneling.png" width="440"> |

*default chose `w0`: v0 is the ground state, spread over both wells.*  
*argmin w0: objective 0.900407 via newton, converged, violation 3.6e-13*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

w1 over a: 9 of 9 converged

<img src="view-0.png" width="640">

```math
E_j=\min_{\psi_j}\int_{-6}^{6}\tfrac12\psi_j'^2+\tfrac18(x^2-a^2)^2\psi_j^2\ \ \text{s.t.}\ \int_{-6}^{6}\psi_j^2=1,\ \int_{-6}^{6}\psi_1\psi_0=0,\qquad\mathrm{split}=\frac{\psi_0(0)\,\psi_1'(0)}{2\int_0^{6}\psi_0\psi_1}\approx E_1-E_0
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
a = 2.0
Vw(x) = (x^2 - a^2)^2 / 8
dpsi(u) = \x. '[x] u(x)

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

split = v0(0.0) * dpsi(v1)(0.0) / (2 * int[x: 0.0..6.0] v0(x) v1(x))

parity0 = int[x: -6..6] v0(x) v0(0 - x)
parity1 = int[x: -6..6] v1(x) v1(0 - x)

-- plotting code follows
:panel the splitting, read off the two states ; well half-separation a ; E1 - E0 ; logy
:add follow w1 a=1..4 (9) plot abs(split)
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=tunneling)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`w0.v0`** -- w0.v0  [solve w0]: 601 points

<img src="artifact-0-w0.v0.png" width="560">

**`w1.v1`** -- w1.v1  [solve w1]: 601 points

<img src="artifact-1-w1.v1.png" width="560">

