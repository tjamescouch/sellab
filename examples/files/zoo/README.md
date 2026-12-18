# zoo

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/zoo/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/zoo/zoo.png" width="440"> |

*default chose `oracle` -- 'W' is the only drawable value in the witness*  
*argmax oracle: objective 0.947638 via adam(0.1, 120), no convergence verdict (fixed budget)*

```math
\theta_k=\arg\max_{W}\ \mathbb E_c\,\mathrm{sur}(W,\theta_{k-1},c)-\beta\,\mathrm{KL}\big(\pi_W\,\|\,\pi_{W_0}\big),\qquad\mathrm{sur}\in\{\text{REINFORCE},\ \text{PPO-clip},\ \text{GRPO},\ \dots\}
```

<details><summary>the program (paste it into sellab -- the :use line fetches its data)</summary>

```sel
:use zoo
-- The policy-gradient family on the same testbed. Each method is an
-- iterated selection: step k maximises a surrogate built from G answers
-- sampled from the previous iterate, minus a KL penalty to the reference --
-- and the methods differ ONLY in the advantage line. `oracle` maximises
-- the exact expected reward (no sampling): the ceiling.

-- math: \theta_k=\arg\max_{W}\ \mathbb E_c\,\mathrm{sur}(W,\theta_{k-1},c)-\beta\,\mathrm{KL}\big(\pi_W\,\|\,\pi_{W_0}\big),\qquad\mathrm{sur}\in\{\text{REINFORCE},\ \text{PPO-clip},\ \text{GRPO},\ \dots\}

pi(W, c)      = %[a] -W[c, a]
logp(W, c, a) = log pi(W, c) a

prompts = data(zoo_cs)
score(W) = E[c ~ prompts] E[a ~ pi(W, c)] zoo_r[c, a]
kl(W, c) = E[a ~ pi(W, c)] (logp(W, c, a) - logp(zoo_W0, c, a))

G   = 16
e   = 0.2
bkl = 0.03

-- REINFORCE: raw score-function surrogate, no baseline
surRF(W, Wo, c) = +[g] logp(W, c, s[g]) R[g] / G
  where s    = draw(pi(Wo, c), G)
        R[g] = zoo_r[c, s[g]]

thRF[k] = @+[W: [zoo_C, zoo_K]] E[c ~ prompts] surRF(W, thRF[k-1], c) - bkl kl(W, c)
thRF[0] = zoo_W0
thRF via adam(0.1, 4) iterations 15
curveRF[k] = score(thRF[k])

-- RLOO: leave-one-out baseline
surLO(W, Wo, c) = +[g] logp(W, c, s[g]) (R[g] - (tot - R[g]) / (G - 1)) / G
  where s    = draw(pi(Wo, c), G)
        R[g] = zoo_r[c, s[g]]
        tot  = +[h] R[h]

thLO[k] = @+[W: [zoo_C, zoo_K]] E[c ~ prompts] surLO(W, thLO[k-1], c) - bkl kl(W, c)
thLO[0] = zoo_W0
thLO via adam(0.1, 4) iterations 15
curveLO[k] = score(thLO[k])

-- GRPO: clipped ratio, group-normalised advantage
surGR(W, Wo, c) = +[g] min(rho[g] A[g], clip(rho[g], 1 - e, 1 + e) A[g]) / G
  where s      = draw(pi(Wo, c), G)
        R[g]   = zoo_r[c, s[g]]
        A[g]   = (R[g] - mean(R)) / (std(R) + 1e-6)
        rho[g] = exp(logp(W, c, s[g]) - logp(Wo, c, s[g]))

thGR[k] = @+[W: [zoo_C, zoo_K]] E[c ~ prompts] surGR(W, thGR[k-1], c) - bkl kl(W, c)
thGR[0] = zoo_W0
thGR via adam(0.1, 4) iterations 15
curveGR[k] = score(thGR[k])

-- Dr. GRPO: mean-centred advantage, no std division (the one-line edit)
surDR(W, Wo, c) = +[g] min(rho[g] A[g], clip(rho[g], 1 - e, 1 + e) A[g]) / G
  where s      = draw(pi(Wo, c), G)
        R[g]   = zoo_r[c, s[g]]
        A[g]   = R[g] - mean(R)
        rho[g] = exp(logp(W, c, s[g]) - logp(Wo, c, s[g]))

thDR[k] = @+[W: [zoo_C, zoo_K]] E[c ~ prompts] surDR(W, thDR[k-1], c) - bkl kl(W, c)
thDR[0] = zoo_W0
thDR via adam(0.1, 4) iterations 15
curveDR[k] = score(thDR[k])

-- the exact-expectation ceiling: no sampling at all
oracle = @+[W: [zoo_C, zoo_K]] E[c ~ prompts] (E[a ~ pi(W, c)] zoo_r[c, a]) - bkl kl(W, c)
oracle via adam(0.1, 120)
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=zoo)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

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

