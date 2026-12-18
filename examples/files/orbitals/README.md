# orbitals

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/orbitals/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/orbitals/orbitals.png" width="440"> |

*default chose `s1` -- 'us' is the only drawable value in the witness*  
*argmin s1: objective 1.50002 via newton, converged, violation 2.1e-13*

```math
\min_{u}\ \int_{[-4,4]^3}\Big(\tfrac12|\nabla u|^2+\tfrac12 r^2u^2\Big)\quad\text{s.t.}\quad\int u^2=1\ \ \big(\text{and }\textstyle\int u\,u_j=0\text{ against the states below}\big)
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- The orbitals of an artificial atom.
--
-- A quantum dot is an electron in a (roughly harmonic) trap: an atom built
-- inside a semiconductor, with s, p and d shells like any other atom. Each
-- orbital is a selection -- the lowest-energy normalised wavefunction
-- orthogonal to the shells below it -- over a function of THREE variables:
-- 16^3 = 4,096 Chebyshev coefficients per orbital, so Newton runs
-- matrix-free. The witness objective is the energy level, and the trap has
-- exact answers: E = 3/2, 5/2, 7/2 and Gaussian-times-polynomial orbitals.

-- math: \min_{u}\ \int_{[-4,4]^3}\Big(\tfrac12|\nabla u|^2+\tfrac12 r^2u^2\Big)\quad\text{s.t.}\quad\int u^2=1\ \ \big(\text{and }\textstyle\int u\,u_j=0\text{ against the states below}\big)

V(x, y, z) = 0.5 (x^2 + y^2 + z^2)


-- separable sketches of each shell (zero is a symmetric saddle): a
-- Gaussian cloud, and the same cloud with the right angular factor
gs3(x, y, z) = exp(-(x^2 + y^2 + z^2) / 2)
gp3(x, y, z) = z gs3(x, y, z)
gd3(x, y, z) = x y gs3(x, y, z)

s1 = @[us: (R, R, R) -> R]
  int[x: -4..4, y: -4..4, z: -4..4]
    (0.5 (('[x] us(x, y, z))^2 + ('[y] us(x, y, z))^2 + ('[z] us(x, y, z))^2)
     + V(x, y, z) us(x, y, z)^2)
  st int[x: -4..4, y: -4..4, z: -4..4] us(x, y, z)^2 = 1
s1 via newton disc us: cheb(16, 16, 16) quad 20 start us: gs3

p2 = @[up: (R, R, R) -> R]
  int[x: -4..4, y: -4..4, z: -4..4]
    (0.5 (('[x] up(x, y, z))^2 + ('[y] up(x, y, z))^2 + ('[z] up(x, y, z))^2)
     + V(x, y, z) up(x, y, z)^2)
  st int[x: -4..4, y: -4..4, z: -4..4] up(x, y, z)^2 = 1,
     int[x: -4..4, y: -4..4, z: -4..4] up(x, y, z) us(x, y, z) = 0
p2 via newton disc up: cheb(16, 16, 16) quad 20 start up: gp3

d3 = @[ud: (R, R, R) -> R]
  int[x: -4..4, y: -4..4, z: -4..4]
    (0.5 (('[x] ud(x, y, z))^2 + ('[y] ud(x, y, z))^2 + ('[z] ud(x, y, z))^2)
     + V(x, y, z) ud(x, y, z)^2)
  st int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z)^2 = 1,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) us(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) up(x, y, z) = 0
d3 via newton disc ud: cheb(16, 16, 16) quad 20 start ud: gd3
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=orbitals)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`s1.us`** -- s1.us  [solve s1]: MPR, 49x49x49

<img src="artifact-0-s1.us.png" width="560">

