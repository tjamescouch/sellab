# qbounce

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/qbounce/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/qbounce/qbounce.png" width="440"> |

*solved `n1`; the program's own `picture` definition drew it*  
*argmin n1: objective 1.85576 via newton, converged, violation 1.3e-11*

```math
E_n = min_u int_0^Zm ( u'(z)^2/2 + z u(z)^2 ) dz,  int u^2 = 1,
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- A neutron bouncing on a mirror under gravity: -u''/2 + z u, u(0) = 0.
-- In these units the eigenvalues are the negated Airy zeros divided by 2^(1/3),
-- and one unit of z is (hbar^2 / (m^2 g))^(1/3) = 7.40 micrometres: quantum
-- mechanics at a scale you could almost see.
--
-- math: E_n = min_u int_0^Zm ( u'(z)^2/2 + z u(z)^2 ) dz,  int u^2 = 1,
--       orthogonal to the states below; E_n = -a_n / 2^(1/3)
--
-- The envelope z (Zm - z) pins u at the mirror and the far wall; it is
-- divided by Zm^2/4 so it stays O(1) and the gradient test is meaningful.
Zm = 14.0
bz(w)  = \z. z * (Zm - z) * w(z) / 49.0
dbz(w) = \z. '[z] bz(w)(z)
b1s(z) = exp(-(z - 1.5)^2)
b2s(z) = (z - 2.5) * exp(-(z - 2.5)^2 / 2.0)
b3s(z) = ((z - 3.5)^2 - 1.0) * exp(-(z - 3.5)^2 / 3.0)

n1 = @[a1: R -> R] int[z: 0.0..Zm] (0.5 * dbz(a1)(z)^2 + z * bz(a1)(z)^2)
  st int[z: 0.0..Zm] bz(a1)(z)^2 = 1
n1 via newton disc a1: cheb(48) quad 80 start a1: b1s

n2 = @[a2: R -> R] int[z: 0.0..Zm] (0.5 * dbz(a2)(z)^2 + z * bz(a2)(z)^2)
  st int[z: 0.0..Zm] bz(a2)(z)^2 = 1,
     int[z: 0.0..Zm] bz(a2)(z) * bz(a1)(z) = 0
n2 via newton disc a2: cheb(48) quad 80 start a2: b2s

n3 = @[a3: R -> R] int[z: 0.0..Zm] (0.5 * dbz(a3)(z)^2 + z * bz(a3)(z)^2)
  st int[z: 0.0..Zm] bz(a3)(z)^2 = 1,
     int[z: 0.0..Zm] bz(a3)(z) * bz(a1)(z) = 0,
     int[z: 0.0..Zm] bz(a3)(z) * bz(a2)(z) = 0
n3 via newton disc a3: cheb(48) quad 80 start a3: b3s

-- the picture: the ground state's density against height, micrometre-
-- scale quantum mechanics -- not the raw helper a1
-- xaxis: height z  (units of 7.39 um)
picture[i: 0..240] = bz(a1)(zi)^2
  where zi = Zm * i / 240
picture_x[i: 0..240] = Zm * i / 240
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=qbounce)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`n1.a1`** -- n1.a1  [solve n1]: 601 points

<img src="artifact-0-n1.a1.png" width="560">

