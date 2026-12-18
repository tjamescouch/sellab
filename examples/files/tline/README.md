# tline

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/tline/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/tline/tline.png" width="440"> |

*default chose `cw` -- 'f' is the only drawable value in the witness*  
*argmin cw: objective 2.8596 via lbfgs >> newton, converged, violation 2.8e-10*

```math
\min_{f}\ \int_a^b\pi\,r\,f'(r)^2\,dr\quad\text{s.t.}\quad f(a)=1,\ f(b)=0\qquad\text{(the coax potential; }C\text{ and }L\text{ fall out of the minimum)}
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- The coax cable's two per-unit-length constants, each its own argmin.
--
-- Capacitance is Dirichlet's principle: among all potentials with phi = 1
-- on the inner conductor (r = a) and 0 on the outer (r = b), the field
-- minimizes the stored electrostatic energy W = C V^2 / 2, so C = 2 W at
-- unit voltage (eps = 1, per unit length, the 2 pi r from the area
-- element):
-- inner and outer conductor radii; reference.py pins the same values
-- math: \min_{f}\ \int_a^b\pi\,r\,f'(r)^2\,dr\quad\text{s.t.}\quad f(a)=1,\ f(b)=0\qquad\text{(the coax potential; }C\text{ and }L\text{ fall out of the minimum)}

a = 1.0
b = 3.0

cw = @[f: R -> R] int[r: a..b] pi * r * (('[r] f(r))^2)
  st f(a) = 1, f(b) = 0
cw via lbfgs >> newton disc f: cheb(16) quad 48

-- Inductance is the magnetostatic dual: the flux function A with unit
-- flux between the conductors minimizes W = Phi^2 / (2 L), so L = 1 / (2 W)
-- at unit flux (mu = 1). For a TEM cross-section this is the conjugate
-- Laplace problem -- for the symmetric coax, literally the same one --
-- and that coincidence is exactly why L C = mu eps for every TEM line.
lw = @[f: R -> R] int[r: a..b] pi * r * (('[r] f(r))^2)
  st f(a) = 1, f(b) = 0
lw via lbfgs >> newton disc f: cheb(16) quad 48
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=tline)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`cw.f`** -- cw.f  [solve cw]: 601 points

<img src="artifact-0-cw.f.png" width="560">

