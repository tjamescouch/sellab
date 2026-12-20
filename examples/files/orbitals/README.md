# orbitals

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/orbitals/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/orbitals/orbitals.png" width="440"> |

*default chose `s1` -- 'us' is the only drawable value in the witness*  
*argmin s1: objective 1.50002 via eigen, converged, violation 4.4e-16*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

us, up, ud: 16000 points each, drawn from the solved function squared; blue is positive, red negative

<img src="view-0.png" width="640">

```math
\min_{u}\ \int_{[-4,4]^3}\Big(\tfrac12|\nabla u|^2+\tfrac12 r^2u^2\Big)\quad\text{s.t.}\quad\int u^2=1\ \ \big(\text{and }\textstyle\int u\,u_j=0\text{ against the states below}\big)
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- The orbitals of an artificial atom.
--
-- A quantum dot is an electron in a (roughly harmonic) trap: an atom built
-- inside a semiconductor, with s, p and d shells like any other atom. Each
-- orbital is a selection -- the lowest-energy normalised wavefunction
-- orthogonal to the states below it -- over a function of THREE variables:
-- 16^3 = 4,096 Chebyshev coefficients per orbital. The witness objective is the energy level, and the trap has
-- exact answers: E = 3/2, 5/2, 7/2 and Gaussian-times-polynomial orbitals.

-- math: \min_{u}\ \int_{[-4,4]^3}\Big(\tfrac12|\nabla u|^2+\tfrac12 r^2u^2\Big)\quad\text{s.t.}\quad\int u^2=1\ \ \big(\text{and }\textstyle\int u\,u_j=0\text{ against the states below}\big)

V(x, y, z) = 0.5 (x^2 + y^2 + z^2)


s1 = @[us: (R, R, R) -> R]
  int[x: -4..4, y: -4..4, z: -4..4]
    (0.5 (('[x] us(x, y, z))^2 + ('[y] us(x, y, z))^2 + ('[z] us(x, y, z))^2)
     + V(x, y, z) us(x, y, z)^2)
  st int[x: -4..4, y: -4..4, z: -4..4] us(x, y, z)^2 = 1
s1 via eigen disc us: cheb(16, 16, 16) quad 20

-- The p shell has three members of equal energy. In this trap the two that
-- point along x and y are x us and y us; ruling them out leaves the one along z.
p2 = @[up: (R, R, R) -> R]
  int[x: -4..4, y: -4..4, z: -4..4]
    (0.5 (('[x] up(x, y, z))^2 + ('[y] up(x, y, z))^2 + ('[z] up(x, y, z))^2)
     + V(x, y, z) up(x, y, z)^2)
  st int[x: -4..4, y: -4..4, z: -4..4] up(x, y, z)^2 = 1,
     int[x: -4..4, y: -4..4, z: -4..4] up(x, y, z) us(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] up(x, y, z) x us(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] up(x, y, z) y us(x, y, z) = 0
p2 via eigen disc up: cheb(16, 16, 16) quad 20

-- The d shell lies above those: six states of equal energy, with the factors
-- x^2, y^2, z^2, x y, x z and y z. The same trick leaves x y (up is z us,
-- rescaled, so z up stands for z^2).
d3 = @[ud: (R, R, R) -> R]
  int[x: -4..4, y: -4..4, z: -4..4]
    (0.5 (('[x] ud(x, y, z))^2 + ('[y] ud(x, y, z))^2 + ('[z] ud(x, y, z))^2)
     + V(x, y, z) ud(x, y, z)^2)
  st int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z)^2 = 1,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) us(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) x us(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) y us(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) up(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) x^2 us(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) y^2 us(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) z up(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) x up(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) y up(x, y, z) = 0
d3 via eigen disc ud: cheb(16, 16, 16) quad 20

-- plotting code follows
:dark
:cloud s1, p2, d3
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=orbitals)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`s1.us`** -- s1.us  [solve s1]: MPR, 49x49x49

<img src="artifact-0-s1.us.png" width="560">

**`p2.up`** -- p2.up  [solve p2]: MPR, 49x49x49

<img src="artifact-1-p2.up.png" width="560">

**`d3.ud`** -- d3.ud  [solve d3]: MPR, 49x49x49

<img src="artifact-2-d3.ud.png" width="560">

