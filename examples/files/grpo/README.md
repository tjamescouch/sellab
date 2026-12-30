# grpo

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/grpo/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/grpo/grpo.png" width="440"> |

*no selection to certify: the program's own `picture` definition, evaluated*  
*evaluated; nothing here is solved to a convergence verdict*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

2 panels

<img src="view-0.png" width="640">

```math
\theta_k=\arg\max_{W}\ \mathbb E_c\Big[\tfrac1G\sum_g\min\big(\rho_gA_g,\ \mathrm{clip}(\rho_g,1 \pm \epsilon)\,A_g\big)-\beta\,\mathrm{KL}\big(\pi_W(\cdot|c)\,\|\,\pi_{W_0}(\cdot|c)\big)\Big],\quad\rho_g=\tfrac{\pi_W(s_g|c)}{\pi_{\theta_{k-1}}(s_g|c)},\ A_g=\tfrac{R_g-\bar R}{\mathrm{std}(R)+10^{-6}}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
:use grpo
pi(W, c)      = %[a] -W[c, a]
logp(W, c, a) = log pi(W, c) a

surrogate(W, Wo, c) = +[g] min(rho[g] A[g], clip(rho[g], 1 - e, 1 + e) A[g]) / G
  where s      = draw(pi(Wo, c), G)
        R[g]   = r[c, s[g]]
        A[g]   = (R[g] - mean(R)) / (std(R) + 1e-6)
        rho[g] = exp(logp(W, c, s[g]) - logp(Wo, c, s[g]))

kl(W, c)  = E[a ~ pi(W, c)] (logp(W, c, a) - logp(W0, c, a))

prompts   = data(cs)
th[k]     = @+[W: [C, K]] E[c ~ prompts] surrogate(W, th[k-1], c) - b kl(W, c)
th[0]     = W0
th via adam(0.05, 4) iterations 40

score(W)  = E[c ~ prompts] E[a ~ pi(W, c)] r[c, a]
curve[k]  = score(th[k])

picture[k: 0..40] = curve[k]

-- plotting code follows
:panel expected reward, from the exact score ; policy iteration k ; expected reward ; ylim=0..1
:add curve curve
:panel the final policy ; answer a ; prompt c
fin[c: 0..31, a: 0..15] = exp(logp(th[40], c, a))
:add image fin ; origin=upper, cmap=magma, aspect=auto, bar
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=grpo)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

