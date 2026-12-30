# Learning from first principles, lab 04: a fall needs a control

## The loss fell after I added a learner. Would it have fallen anyway?

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in computer science, statistics, physics or engineering.
**Prerequisites:** [lab 02](../lab02-transformer/README.md) and [lab 03](../lab03-grpo/README.md). This lab joins the two: a transformer-like predictor, and a second learner trained by reward.
**Tested against:** sel at commit `b264961` (its main branch) and at `49f054a` (a working checkout), with identical output on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

A predictor is given a second learner, a router that decides where it may look, trained by reward from the predictor's own loss. Over eight rounds the held-out loss falls from 1.388 to 0.834. That is the result one would report. Run it again with the router frozen, never updated, and the loss falls from 1.388 to 0.838. The router's learning accounts for 0.004 of a fall of 0.55. The router did learn something: its weight on the right place rose from 0.31 to 0.41. But that is a statement about the router, and the loss does not show it. A third run, with the router handed the answer, reaches 0.741: there was 0.097 to be had, and by position it is exactly two places in the window that both other runs never solve.

Students see this with **one program** and three arms: the router learned, frozen, and given the answer.

### Three arms, eight rounds

| Arm | Held-out loss, round 0 | After 8 rounds | Solvable positions still at chance, of 15 | Router's weight on the right block |
|---|---:|---:|---|---:|
| router learned | 1.388 | 0.834 | 2 (positions 15, 16) | 0.31 to 0.41 |
| router frozen | 1.388 | 0.838 | 2 (positions 14, 15) | 0.31 |
| router given the answer | 0.838 | 0.741 | none | 1.00 |

Chance is 1.386. The floor is 0.349.

### Teaching objective in one sentence

Students should leave able to ask of any improvement what would have happened without the thing credited for it, to run that control, to bound what was available with a best case, and to tell a change in a component from a change in the result.

---

## 2. The source

Included in [`handouts/slowrl.sel`](handouts/slowrl.sel), with its text, [`handouts/duallag.txt`](handouts/duallag.txt). It is `slowrl.sel` from sel's gallery, unchanged.

```math
\begin{aligned}
\mathrm{fit}&=\arg\min\ \mathbb E_{(x,y)\sim D_{\mathrm{tr}}}\ \frac1L\sum_i\mathrm{xent}\big(\mathrm{net}(x)_i,\,y_i\big) \\
\mathrm{net}&=\mathrm{out}(16,V)\circ\mathrm{ffn}(16,32)\circ\mathrm{mix}(16,8)\circ\mathrm{posenc}(L,16)\circ\mathrm{embed}(V,16) \\
\mathrm{mix}(d_m,d_k)&:\ y_i=\mathit{xs}_i+\mathit{yf}_i+\mathrm{has\_c}_i\sum_b\mathit{PI}_{ib}\,\mathrm{pick}(i,b) \\
\mathit{yf}_i&=\sum_j\frac{e^{(\mathit{qf}_i\cdot\mathit{kf}_j-\mathit{Mf}_{ij})/\sqrt{d_k}}}{\sum_{j'}e^{(\mathit{qf}_i\cdot\mathit{kf}_{j'}-\mathit{Mf}_{ij'})/\sqrt{d_k}}}\,\mathit{vf}_j \\
\mathrm{pick}(i,b)&=\sum_j\frac{e^{(\mathit{qf}_i\cdot\mathit{kf}_j-M_{ij}-\mathit{Mw}_{bj})/\sqrt{d_k}}}{\sum_{j'}e^{(\mathit{qf}_i\cdot\mathit{kf}_{j'}-M_{ij'}-\mathit{Mw}_{bj'})/\sqrt{d_k}}}\,\mathit{vf}_j \\
\mathit{qf}_i&=W_q\,\mathrm{rms}(\mathit{xs}_i),\qquad \mathit{kf}_j=W_k\,\mathrm{rms}(\mathit{xs}_j),\qquad \mathit{vf}_j=W_v\,\mathrm{rms}(\mathit{xs}_j)
\end{aligned}
```

```sel
C   = text("duallag.txt")
V   = vocab(C)
L   = 24
W   = 4.0
B   = 4.0
D   = windows(C, L)
Dtr = train(D, 0.9)
Dte = test(D, 0.9)

pos  = linspace(0, L - 1, L)
bidx = linspace(0, 5, 6)

M[i, j]    = 1e9 ((pos[j] - pos[i]) > 0)
Mf[i, j]   = 1e9 (((pos[j] - pos[i]) > 0) + ((pos[i] - pos[j]) >= W))
has_c[i]   = (pos[i] >= 2.0 * B)
in_b[b, j] = ((pos[j] >= (bidx[b] * B)) * (pos[j] < ((bidx[b] + 1) * B)))
Mw[b, j]   = 1e9 (1.0 - in_b[b, j])

rms(x) = x / sqrt(mean(x^2) + 1e-6)

embed(v, d)  ? Em[v, d] = \x. Em[x]
posenc(n, d) ? P[n, d]  = \xs. xs + P
ffn(dm, dh)  ? W1[dh, dm], b1[dh], W2[dm, dh], b2[dm] = map(\x. x + W2 relu(W1 x + b1) + b2)
out(dm, v)   ? Wo[v, dm] = map(\x. Wo norm(x))

mix(dm, dk) ? Wq[dk, dm], Wk[dk, dm], Wv[dm, dm] = \xs. y
  where xn[i] = rms(xs[i]),
        qf[i] = Wq xn[i],
        kf[j] = Wk xn[j],
        vf[j] = Wv xn[j],
        yf[i] = E[j ~ %[j; sqrt(dk)] (Mf[i, j] - (qf[i] . kf[j]))] vf[j],
        pick(i, b) = E[j ~ %[j; sqrt(dk)] ((M[i, j] + Mw[b, j]) - (qf[i] . kf[j]))] vf[j],
        yc[i] = has_c[i] * (+[b] PI[i, b] pick(i, b)),
        y[i] = xs[i] + yf[i] + yc[i]

net = embed(V, 16) >> posenc(L, 16) >> mix(16, 8) >> ffn(16, 32) >> out(16, V)

fit = @ E[(x, y) ~ Dtr] +[i] xent(net(x)[i], y[i]) / L
fit via adam(0.01, 250) batch 32

loss  = E[(x, y) ~ Dte] +[i] xent(net(x)[i], y[i]) / L
ploss = E[(x, y) ~ Dte] posxent
  where posxent[i] = xent(net(x)[i], y[i])

picture[i: 0..L-1] = E[(x, y) ~ Dte] xent(net(x)[i], y[i])
```

```math
\text{fit}=\arg\min_{\Theta}\ \mathbb{E}_{(x,y)\sim D_{\mathrm{tr}}}\ \frac1L\sum_i \mathrm{xent}\big(\mathrm{net}_\Theta(x)_i,\ y_i\big),\qquad \mathrm{mix}(xs)_i = xs_i + \underbrace{\mathbb{E}_{j\sim\text{near}(i)}\big[v_j\big]}_{\text{the last 4 letters}} + \underbrace{\sum_b \Pi_{ib}\ \mathbb{E}_{j\sim\text{block }b}\big[v_j\big]}_{\text{one block, weighted by the router}}
```

The router's update is outside the program, in the driver:

```math
\theta\leftarrow\theta+\eta\,\frac1G\sum_{g,i}\min\big(\rho\,A_g,\ \mathrm{clip}(\rho,1\pm\epsilon)A_g\big)\nabla_\theta\log\pi_\theta(b_{g,i}\,|\,i),\qquad A_g=\frac{R_g-\bar R}{\mathrm{std}\,R},\quad R_g=-\mathrm{loss}(\text{predictor}\,|\,\text{routing}_g)
```

Things to know before class:

- **The text** is 20,010 letters from `a`, `b`, `c`, `d`. The rule: the next letter is (the letter 2 back + the letter 10 back) mod 4, nine times in ten, and random otherwise. Either letter alone says nothing about the next.
- **The floor and chance** are as in lab 02: 0.349 for a predictor that knows the rule, 1.386 for one that does not.
- **`mix`** is attention with two branches. The near branch (`yf`) sees the last 4 letters, which covers the letter 2 back. The far branch (`yc`) reads one block of 4 letters, anywhere earlier in the window; `PI[i, b]` says how much position `i` reads block `b`. The letter 10 back can only arrive through the far branch.
- **`PI` is the router.** It is data: the program is handed it and no gradient passes through it.
- **Two learners.** Each round, Adam trains the predictor for 250 steps under the current `PI`. Then the router is moved by reward: 16 whole tables are sampled from it, each is scored by the predictor's held-out loss, and choices that scored better than the group's average are made more likely. This is lab 03's method.
- **`ploss`** is the held-out loss at each of the 24 positions.
- **Which positions can be solved.** The letter needed is 9 positions before position `i` (10 before the letter being predicted). For positions 0 to 8 it lies outside the window. Positions 9 to 23, fifteen of them, can be solved.

---

## 3. Measured results

Produced by the driver in section 9.

| Arm | Held-out loss, round 0 | After 8 rounds | Solvable positions still at chance, of 15 | Loss at the rest | Router's weight on the right block, first | Last |
|---|---:|---:|---|---:|---:|---:|
| frozen | 1.388 | 0.838 | 2 (14, 15) | 0.37 | 0.309 | 0.309 |
| given | 0.838 | 0.741 | 0 (none) | 0.35 | 1.000 | 1.000 |
| learned | 1.388 | 0.834 | 2 (15, 16) | 0.36 | 0.308 | 0.413 |

"At chance" means a loss above 1.0; those positions are at 1.39. The router's weight on the right block is averaged over the fifteen solvable positions; "first" is after the first round's update.

**Held-out loss by round:**

| Round | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| learned | 1.388 | 1.375 | 0.922 | 0.858 | 0.845 | 0.836 | 0.837 | 0.834 |
| frozen | 1.388 | 1.366 | 0.967 | 0.919 | 0.893 | 0.887 | 0.844 | 0.838 |
| given | 0.838 | 0.742 | 0.741 | 0.741 | 0.741 | 0.741 | 0.741 | 0.741 |

**The learned arm's rewards.** The spread (standard deviation) of the 16 sampled tables' rewards is 0.00015 at round 0 and 0.201 at round 2, its largest.

**The positions that cannot be solved,** 0 to 8, are at chance in every arm (the driver asserts above 1.3).

What sel prints for the learned arm's last round ([`handouts/learned.witness.txt`](handouts/learned.witness.txt)):

```text
argmin fit: objective 0.829298 via adam(0.01, 250)
  ran 250 steps, gradient norm 1.36e-01
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab04_slowrl.py lab04_out

The driver takes about 3 minutes and about 7 GB of memory at its peak. It checks all three arms against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `slowrl.sel`, `duallag.txt`, `learned.witness.txt`, and the figures in [`handouts/`](handouts/).

**There is no live session for this lab.** The program is handed its router as data each round, and the router's update is in the driver. Students who want to run it should run the driver.

[`handouts/slowrl_runs.npz`](handouts/slowrl_runs.npz) holds what the figures draw, for each arm: the held-out loss by round (`loss_<arm>`), the final loss at each position (`by_position_<arm>`), the router's average weight on the right block by round (`weight_<arm>`), and its final weight on the right block at each solvable position (`right_weight_<arm>`). The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: a rule that needs two looks

Write the rule on the board: next = (2 back + 10 back) mod 4. Students check that one of the two letters alone is useless: whatever the letter 2 back is, the sum can still be anything.

Students read the program. Two things to find: the two branches of `mix`, and `PI`. Ask where `PI` is defined. It is not: it comes from outside.

Describe the two learners. The predictor learns by gradient under whatever router it is handed. The router learns by reward: try some tables, see which made the predictor's loss lower, lean that way. No one tells the router where the far letter is.

### 15 to 30: the result

Show [`handouts/loss_by_round.png`](handouts/loss_by_round.png), with only the learned curve and the two dashed lines uncovered:

<img src="handouts/loss_by_round.png" width="560" alt="Held-out loss against round, 0 to 7, with dashed lines at chance, 1.386, and the floor, 0.349. Router learned: 1.39 at rounds 0 and 1, dropping to 0.92 at round 2, then easing to 0.83. Router frozen: the same start, 0.97 at round 2, easing more slowly to 0.84. Router given the answer: 0.84 at round 0 and flat at 0.74 from round 1">

The loss starts at chance, 1.388, and ends at 0.834.

Ask the class to write one sentence reporting this result. Most will write something like: "a router trained by reward from the model's own loss brings the loss from 1.39 to 0.83."

Ask: what in that sentence has been shown, and what is assumed?

### 30 to 45: the control

What was assumed is the word "brings". To credit the router's learning, we need the same run without it.

The control: the same program, the same seeds, the same eight rounds; the router's update is switched off. It stays where it began, every allowed block weighted equally.

Students predict the control's final loss. Take numbers.

Uncover the frozen curve: 0.838.

The fall from 1.388 was 0.554 with the router learning and 0.550 without. Its learning is worth 0.004.

How can a router that never learns work? `PI` is a soft table. With three blocks allowed, the right one gets a third of the weight from the start. The predictor reads it through the mixture and learns to use what it finds.

A sentence for students:

> I had a before and an after. I did not have a without.

### 45 to 60: what the router did learn

The router is not idle. Show [`handouts/the_router.png`](handouts/the_router.png):

<img src="handouts/the_router.png" width="760" alt="Left: the router's average weight on the right block by round. Learned rises steadily from 0.31 to 0.41; frozen is flat at 0.31. Right: the same weight after 8 rounds at each solvable position, 9 to 23. Frozen steps down 0.50, 0.33, 0.25, 0.20 as more blocks become allowed. Learned is above it at positions 9 to 14, between 0.48 and 0.76, and close to it from position 15 on">

Its weight on the block that holds the far letter rose from 0.31 to 0.41, round after round, while the frozen router's cannot move. At positions 9 to 14 it reaches 0.48 to 0.76.

So there are two true statements:

- the router learned where to look (0.31 to 0.41);
- its learning did not change the loss (0.004).

The first is about a component. The second is about the result. A report that gives the first and lets the reader assume the second has misled.

One more reading from the driver's output: the spread of rewards across the 16 sampled tables. At round 0 it is 0.00015: every table scores the same, because the untrained predictor ignores the far branch. By round 2 it is 0.20. The router cannot begin to learn until the predictor has; and the predictor, as the control shows, does not wait for it.

### 60 to 75: how much was there to gain?

Maybe the router has nothing to offer here. Test that with a best case: hand the router the answer. All its weight on the right block, from the start.

Uncover the third curve: 0.741, reached by round 1.

So there was 0.097 available between the frozen router and a perfect one, and learning captured 0.004 of it.

Where is the 0.097? Show [`handouts/loss_by_position.png`](handouts/loss_by_position.png):

<img src="handouts/loss_by_position.png" width="760" alt="Final held-out loss at each of 24 positions for three arms, with a dashed line at the floor, 0.349. All three are at 1.39 for positions 0 to 8. Router learned: on the floor from position 9 to 23 except positions 15 and 16, which are at 1.39. Router frozen: the same with positions 14 and 15 at 1.39, and slightly above the floor from 17 on. Router given the answer: on the floor at every position from 9 to 23">

As in lab 02, the loss is not spread evenly.

- Positions 0 to 8 are at chance in all three arms. The far letter is outside the window. Nothing could help.
- Given the answer, positions 9 to 23 are all at the floor.
- Learned and frozen each have thirteen positions at the floor and **two at chance**: 15 and 16 for one, 14 and 15 for the other.

Check the arithmetic: `(11 x 1.39 + 13 x 0.36) / 24 = 0.83`, and `(9 x 1.39 + 15 x 0.35) / 24 = 0.74`. The whole difference between a perfect router and either of the others is two positions.

Did the learned router help at its two stuck positions? Read the right panel of `the_router.png` at 15 and 16: weights 0.34 and 0.27, against 0.33 and 0.25 for the frozen one. It had learned least exactly where it was needed.

### 75 to 90: exit ticket

Students answer on paper:

1. Rewrite the one-sentence report from minute 20 so that it is true.
2. What did the "given the answer" arm tell you that the control did not?
3. Name a result you have read where a before and an after were given, and say what the control would be.

Expected: something like "with or without the router's learning, the loss falls from 1.39 to about 0.84; the learning raises the router's weight on the right block from 0.31 to 0.41 and changes the loss by 0.004". That there was something to gain (0.097), so the small effect is not because routing cannot matter. The third is the student's own.

---

## 6. What students hand back

One page, using the tables in sections 1 and 3 and the three figures.

1. State the fall in loss for the learned and the frozen arm, and the difference.
2. State what the router's learning changed, with numbers, and what it did not.
3. From `loss_by_position.png`, account for the final loss of each arm by counting positions.
4. Propose one further arm or measurement that would tell you whether the router's learning matters over a longer run.

**Grading.** For question 1: 0.554 and 0.550; 0.004. For question 2: its weight on the right block, 0.31 to 0.41; not the loss. For question 3: 9 positions out of reach in every arm; 2 more at chance for learned and frozen, none when given the answer. For question 4, any of: more rounds for both arms; several seeds, to see whether 0.004 is larger than the difference between seeds; a text whose far letter is further back, so that the right block starts with a smaller share. A student who reports the learned arm alone has missed the lab.

---

## 7. Instructor notes

- **This control is sel's own.** The gallery's example runs the frozen arm every time and says that the loss "falls almost as far" with the router frozen. This lab adds the best-case arm and the account by position.
- **Is 0.004 more than noise?** I do not know. While exploring I ran the frozen arm on a second seed: 0.848, with positions 13 and 23 stuck. So two frozen runs differ by 0.010, more than the 0.004 between learned and frozen on one seed. That run is not in the driver.
- **Why two positions stay at chance is not explained.** Which two varies with the arm and the seed. They persist: a frozen run of 16 rounds (also exploration, not in the driver) ended at 0.831 with 14 and 15 still stuck. The best-case arm shows the predictor can solve them when the router points at the right block.
- **The lab does not show that reward-trained routing is useless.** It shows that in this run, over eight rounds, the fall in loss cannot be credited to it. The learned arm is ahead at rounds 2 to 5 (0.858 against 0.919 at round 3), which a student may fairly point out; by round 7 the two have met.
- **The "given" arm starts at 0.838,** not at chance: it has had one round of training under the right router before the first measurement.
- **The router's rows for positions with no allowed block** are not meaningful and are not drawn.
- **Identical on both sel versions,** including the saved arrays byte for byte.
- **The driver's router update** follows sel's gallery `run.py`, with the same seeds, and reproduces its figures: 1.388 to 0.834, and 0.31 to 0.41.

---

## 8. Checklist

- [ ] The driver runs and prints `all 3 arms match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `slowrl.sel`, `duallag.txt`, `learned.witness.txt`, and the figures in `handouts/`.
- [ ] Students have written their one-sentence report before the frozen curve is uncovered.

---

## 9. The driver

[`lab04_slowrl.py`](lab04_slowrl.py). It needs only sel (which comes with sellab) and numpy, and reads `handouts/slowrl.sel` and `handouts/duallag.txt`. It runs the three arms for eight rounds each. It writes the head of what sel printed for the learned arm's last round and `slowrl_runs.npz` into the folder it is given, along with a `summary.md` holding the first table of section 3.
