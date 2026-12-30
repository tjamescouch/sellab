# swarm

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/swarm/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/swarm/swarm.png" width="440"> |

*default chose `traj`: p is the path of every robot.*  
*argmin traj: objective 0.0887543 via lbfgs (default), converged, violation 2.9e-08*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin traj: objective 0.0887543 via lbfgs (default), converged, violation 2.9e-08

<img src="view-0.png" width="640">

```sel
:resid traj
```

p[t + 1, i, d] - p[t, i, d]: 2688 values, median 0.00381, middle half -0.0262 to 0.0255, RMS 0.0281, 0 outliers; 3370 of 32832 inequalities tight, 96 equalities held to 2.1e-09; also here: p[t + 1, i, d] - 2 p[t, i, d] + p[t - 1, i, d] (:hist draws any)

<img src="view-1.png" width="640">

```math
\min_{p}\ \tfrac1N\sum_{t,i}\Big(\|p_{t+1,i}-p_{t,i}\|^2+\lambda\,\|p_{t+1,i}-2p_{t,i}+p_{t-1,i}\|^2\Big)\ \ \text{s.t.}\ \ p_0=P_0,\ p_T=P_1,\ \|p_{t,i}-p_{t,j}\|^2\ge d_{\min,ij}^2\ \ (d_{\min,ii}=0)
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
:use swarm
traj = @[p: [T1, N, 2]] ((+[t] +[i] +[d] (p[t+1, i, d] - p[t, i, d])^2)
         + lam (+[t] +[i] +[d] (p[t+1, i, d] - 2 p[t, i, d] + p[t-1, i, d])^2)) / N
  st p[0, i, d] = P0[i, d],
     p[T, i, d] = P1[i, d],
     +[d] (p[t, i, d] - p[t, j, d])^2 >= dmin2[i, j]

-- plotting code follows
:dark
traj
:panel 24 agents cross without touching ; ; ; equal
trail[i: 0..N-1, t: 0..T, d: 0..1] = p[t, i, d]
:add path trail ; width=1.1
:add points P1 ; size=22, color=white
gapx[t: 0..T] = min[i: 0..N-1, j: 0..N-1] select(i = j, 9, sqrt(+[d: 0..1] (p[t, i, d] - p[t, j, d])^2))
line[t: 0..T] = min[i: 0..N-1, j: 0..N-1] select(i = j, 9, sqrt(+[d: 0..1] ((P0[i, d] - P0[j, d]) (1 - t / T) + (P1[i, d] - P1[j, d]) t / T)^2))
:panel the closest pair, held at the limit ; step ; distance
:add curve gapx ; as solved
:add curve line ; dashed, color=gray, as straight lines, which collide
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=swarm)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`traj.p`** -- traj.p  [solve traj]: MPR, 57x24x2

<img src="artifact-0-traj.p.png" width="560">

**`data.P0`** -- data.P0  [data]: 24x2

<img src="artifact-1-data.P0.png" width="560">

**`data.P1`** -- data.P1  [data]: 24x2

<img src="artifact-2-data.P1.png" width="560">

**`data.dmin2`** -- data.dmin2  [data]: 24x24

<img src="artifact-3-data.dmin2.png" width="560">

**`data.T1`** -- data.T1  [data] = 57

**`data.T`** -- data.T  [data] = 56

**`data.N`** -- data.N  [data] = 24

**`data.lam`** -- data.lam  [data] = 2

