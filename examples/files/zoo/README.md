# zoo

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/zoo/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/zoo/zoo.png" width="440"> |

*solved `oracle`; the program's own `picture` definition drew it*  
*argmax oracle: objective 0.947638 via adam(0.1, 120), no convergence verdict (fixed budget)*

```math
\theta_k=\arg\max_{W}\ \mathbb E_c\Big[\mathrm{sur}(W,\theta_{k-1},c)-\beta\,\mathrm{KL}\big(\pi_W(\cdot|c)\,\|\,\pi_{W_0}(\cdot|c)\big)\Big],\qquad\mathrm{sur}\in\{\mathrm{surRF},\ \mathrm{surLO},\ \mathrm{surGR},\ \mathrm{surDR}\}
```

<details><summary>the program (paste it into sellab)</summary>

```sel
:use zoo
pi(W, c)      = %[a] -W[c, a]
logp(W, c, a) = log pi(W, c) a

prompts = data(zoo_cs)
score(W) = E[c ~ prompts] E[a ~ pi(W, c)] zoo_r[c, a]
kl(W, c) = E[a ~ pi(W, c)] (logp(W, c, a) - logp(zoo_W0, c, a))

G   = 16
e   = 0.2
bkl = 0.03

surRF(W, Wo, c) = +[g] logp(W, c, s[g]) R[g] / G
  where s    = draw(pi(Wo, c), G)
        R[g] = zoo_r[c, s[g]]

thRF[k] = @+[W: [zoo_C, zoo_K]] E[c ~ prompts] surRF(W, thRF[k-1], c) - bkl kl(W, c)
thRF[0] = zoo_W0
thRF via adam(0.1, 4) iterations 15
curveRF[k] = score(thRF[k])

surLO(W, Wo, c) = +[g] logp(W, c, s[g]) (R[g] - (tot - R[g]) / (G - 1)) / G
  where s    = draw(pi(Wo, c), G)
        R[g] = zoo_r[c, s[g]]
        tot  = +[h] R[h]

thLO[k] = @+[W: [zoo_C, zoo_K]] E[c ~ prompts] surLO(W, thLO[k-1], c) - bkl kl(W, c)
thLO[0] = zoo_W0
thLO via adam(0.1, 4) iterations 15
curveLO[k] = score(thLO[k])

surGR(W, Wo, c) = +[g] min(rho[g] A[g], clip(rho[g], 1 - e, 1 + e) A[g]) / G
  where s      = draw(pi(Wo, c), G)
        R[g]   = zoo_r[c, s[g]]
        A[g]   = (R[g] - mean(R)) / (std(R) + 1e-6)
        rho[g] = exp(logp(W, c, s[g]) - logp(Wo, c, s[g]))

thGR[k] = @+[W: [zoo_C, zoo_K]] E[c ~ prompts] surGR(W, thGR[k-1], c) - bkl kl(W, c)
thGR[0] = zoo_W0
thGR via adam(0.1, 4) iterations 15
curveGR[k] = score(thGR[k])

surDR(W, Wo, c) = +[g] min(rho[g] A[g], clip(rho[g], 1 - e, 1 + e) A[g]) / G
  where s      = draw(pi(Wo, c), G)
        R[g]   = zoo_r[c, s[g]]
        A[g]   = R[g] - mean(R)
        rho[g] = exp(logp(W, c, s[g]) - logp(Wo, c, s[g]))

thDR[k] = @+[W: [zoo_C, zoo_K]] E[c ~ prompts] surDR(W, thDR[k-1], c) - bkl kl(W, c)
thDR[0] = zoo_W0
thDR via adam(0.1, 4) iterations 15
curveDR[k] = score(thDR[k])

oracle = @+[W: [zoo_C, zoo_K]] E[c ~ prompts] (E[a ~ pi(W, c)] zoo_r[c, a]) - bkl kl(W, c)
oracle via adam(0.1, 120)

picture[c: 0..zoo_C-1] = softmax(oracle[c])
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=zoo)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`oracle.W`** -- oracle.W  [solve oracle, NOT converged]: 16x16

<img src="artifact-0-oracle.W.png" width="560">

**`data.zoo_r`** -- data.zoo_r  [data]: 16x16

<img src="artifact-1-data.zoo_r.png" width="560">

**`data.zoo_W0`** -- data.zoo_W0  [data]: 16x16

<img src="artifact-2-data.zoo_W0.png" width="560">

**`data.zoo_cs`** -- data.zoo_cs  [data]: 16 points

<img src="artifact-3-data.zoo_cs.png" width="560">

**`data.zoo_C`** -- data.zoo_C  [data] = 16

**`data.zoo_K`** -- data.zoo_K  [data] = 16

**`data.zoo_pc`** -- data.zoo_pc  [data]: 4000 points

<img src="artifact-6-data.zoo_pc.png" width="560">

**`data.zoo_pw`** -- data.zoo_pw  [data]: 4000 points

<img src="artifact-7-data.zoo_pw.png" width="560">

**`... 1 more`** -- artifact walk truncated

