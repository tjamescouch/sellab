# ring

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/ring/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/ring/ring.png" width="440"> |

*default chose `ground` -- 'v' is the only drawable value in the witness*  
*argmin ground: objective -0.879142 via eigen, converged, violation 2.2e-16*

## a closer look

One more line each, typed into the same session. The text is what sellab answered.

```sel
:spectrum ground
```

the lowest 12 of 16 levels: -0.879142, then -0.284415 (gap 0.595)

<img src="view-0.png" width="640">

<details><summary>the program (paste it into sellab)</summary>

```sel
-- ring: sixteen sites in a circle, each coupled to its neighbours, on a
-- ground that rises and falls once around, plus a weak long-range term.
-- The state of least energy, and with it every energy the ring has.

n = 16
idx = linspace(0, n - 1, n)
K[i, j] = (2.0 + 0.6 * cos(2 * pi * idx[i] / n)) * (idx[i] = idx[j])
        - (abs(idx[i] - idx[j]) = 1)
        - 0.5 * (abs(idx[i] - idx[j]) = n - 1)
        - 0.15 * cos(0.7 * (idx[i] + idx[j]))

ground = @[v: [n]] v . (K v) st v . v = 1
ground via eigen
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=ring)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`ground.v`** -- ground.v  [solve ground]: 16 points

<img src="artifact-0-ground.v.png" width="560">

