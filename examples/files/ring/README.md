# ring

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/ring/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/ring/ring.png" width="440"> |

*default chose `ground`: v is the bound state the program solves for.*  
*argmin ground: objective -0.879142 via eigen, converged, violation 2.2e-16*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin ground: objective -0.879142 via eigen, converged, violation 2.2e-16

<img src="view-0.png" width="640">

```sel
:spectrum ground
```

the lowest 12 of 16 levels: -0.879142, then -0.284415 (gap 0.595)

<img src="view-1.png" width="640">

```math
\min_{v}\ v^\top K v\quad\text{s.t.}\quad v^\top v = 1
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
n = 16
idx = linspace(0, n - 1, n)
K[i, j] = (2.0 + 0.6 * cos(2 * pi * idx[i] / n)) * (idx[i] = idx[j])
        - (abs(idx[i] - idx[j]) = 1)
        - 0.5 * (abs(idx[i] - idx[j]) = n - 1)
        - 0.15 * cos(0.7 * (idx[i] + idx[j]))

ground = @[v: [n]] v . (K v) st v . v = 1
ground via eigen

-- plotting code follows
:dark
ground
pos[i: 0..n-1, c: 0..1] = select(c, sin(2 pi i / n), cos(2 pi i / n))
:panel the state of least energy ; ; ; equal, bare, xlim=-1.35..1.35, ylim=-1.35..1.35
:add path [cos(s), sin(s)] ; s=0..2*pi ; color=gray, width=0.8
:add points pos colored v ; size=420, bar, cmap=coolwarm
:panel every level, from the one solve ; level ; energy
:add levels ground
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=ring)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`ground.v`** -- ground.v  [solve ground]: 16 points

<img src="artifact-0-ground.v.png" width="560">

