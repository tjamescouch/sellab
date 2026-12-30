# Learning from first principles, lab 03: one reward, thirty-two learners

## An average over learners, and one small term that decides who learns

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in computer science, statistics, physics or engineering.
**Prerequisites:** [lab 02](../lab02-transformer/README.md). A softmax policy; the idea of learning from reward. No prior knowledge of policy-gradient methods.
**Tested against:** sel at commit `b264961` (its main branch) and at `49f054a` (a working checkout), with identical output on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

A policy is trained by reward on 32 prompts and ends with an average reward of 0.70. That does not mean it is 70% of the way on each. Three prompts are exactly where they started, at a probability of 0.06 for the right answer, and the other 29 are near 0.79. Both facts come from one term in the objective, a penalty with a weight of 0.04, and they depend on it in different ways. The ceiling at 0.79 depends on the penalty's size: make it ten times smaller and the ceiling rises to 0.87. Which prompts are left behind does not: with the penalty ten times smaller, the same three are stuck, and the one followed here traces the same path to within 0.005 at every round. Only removing the penalty altogether frees them.

Students see this with **one program**, twenty lines, run four ways and opened prompt by prompt.

### Four variants, seed 0

| Variant | Final reward | Prompts not learned, of 32 | Right answer's probability in the rest |
|---|---:|---:|---:|
| as written (penalty 0.04, groups of 8) | 0.701 | 3 | 0.79 |
| penalty ten times smaller | 0.781 | 3 | 0.87 |
| no penalty | 0.979 | 0 | 0.98 |
| groups of 16 | 0.879 | 0 | 0.88 |

### Teaching objective in one sentence

Students should leave able to open an average into its members, to follow one member through training, to tell which effects of a term depend on its size and which only on its presence, and to test an explanation by changing the term.

---

## 2. The source

Included in [`handouts/grpo.sel`](handouts/grpo.sel). It is `grpo.sel` from sel's gallery without its closing picture line.

```math
\begin{aligned}
\pi(W,c)_a&=\frac{e^{W_{ca}}}{\sum_{a'}e^{W_{ca'}}},\qquad \mathrm{logp}(W,c,a)=\log\pi(W,c)_a \\
\mathrm{surrogate}(W,W_o,c)&=\frac1G\sum_g\min\big(\rho_gA_g,\ \mathrm{clip}(\rho_g,1-e,1+e)\,A_g\big),\qquad s\sim\pi(W_o,c)^G \\
R_g&=r_{c,s_g},\qquad A_g=\frac{R_g-\mathrm{mean}(R)}{\mathrm{std}(R)+10^{-6}},\qquad \rho_g=\exp\big(\mathrm{logp}(W,c,s_g)-\mathrm{logp}(W_o,c,s_g)\big) \\
\mathrm{kl}(W,c)&=\mathbb E_{a\sim\pi(W,c)}\big[\mathrm{logp}(W,c,a)-\mathrm{logp}(W_0,c,a)\big] \\
\mathit{th}_k&=\arg\max_{W\in\mathbb R^{C\times K}}\ \mathbb E_{c\sim\mathrm{prompts}}\big[\mathrm{surrogate}(W,\mathit{th}_{k-1},c)-b\,\mathrm{kl}(W,c)\big],\qquad \mathit{th}_0=W_0 \\
\mathrm{score}(W)&=\mathbb E_{c\sim\mathrm{prompts}}\ \mathbb E_{a\sim\pi(W,c)}\ r_{ca},\qquad \mathrm{curve}_k=\mathrm{score}(\mathit{th}_k)
\end{aligned}
```

```sel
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
```

```math
\theta_k=\arg\max_{W}\ \mathbb E_c\Big[\tfrac1G\sum_g\min\big(\rho_gA_g,\ \mathrm{clip}(\rho_g,1 \pm \epsilon)\,A_g\big)\Big]-\beta\,\mathrm{KL}\big(\pi_W\|\pi_{W_0}\big),\quad\rho_g=\tfrac{\pi_W(s_g|c)}{\pi_{\theta_{k-1}}(s_g|c)},\ A_g=\tfrac{R_g-\bar R}{\mathrm{std}(R)}
```

Things to know before class:

- **The task.** 32 prompts, 16 possible answers each, exactly one right (reward 1; the others 0). The table `r` of which is right is built by the driver from a fixed seed.
- **The policy** `pi(W, c)` is a softmax over the 16 answers for prompt `c`. `W` is a 32 by 16 table of scores, starting at zero: every answer has probability 1/16 = 0.0625.
- **One round.** For each prompt, draw a group of `G = 8` answers from the current policy and look up their rewards. `A[g]` says how each did against the group's average. The surrogate rewards raising the probability of answers that did better.
- **If no answer in the group was right,** every reward is 0, every `A[g]` is 0, and the surrogate says nothing about that prompt this round.
- **The penalty** `b kl(W, c)`, with `b = 0.04`, measures how far the policy has moved from the starting one, and is subtracted.
- **`th[k]`** is the policy after round `k`: the maximiser of surrogate minus penalty, found by 4 steps of Adam from the previous policy. `iterations 40` rounds.
- **`score`** is the exact expected reward of a policy: the probability of the right answer, averaged over prompts. `curve[k]` is the score after round `k`.

---

## 3. Measured results

Produced by the driver in section 9. "Not learned" means the final probability of the right answer is below 0.2. The last column is the median over the other prompts.

| Variant | Seed | Final reward | Prompts not learned, of 32 | Right answer's probability in the rest (median) |
|---|---:|---:|---:|---:|
| as written | 0 | 0.701 | 3 | 0.79 |
| as written | 1 | 0.709 | 4 | 0.80 |
| as written | 2 | 0.742 | 1 | 0.78 |
| as written | 3 | 0.714 | 3 | 0.80 |
| no penalty | 0 | 0.979 | 0 | 0.98 |
| no penalty | 1 | 0.980 | 0 | 0.98 |
| no penalty | 2 | 0.978 | 0 | 0.98 |
| no penalty | 3 | 0.980 | 0 | 0.98 |
| penalty / 10 | 0 | 0.781 | 3 | 0.87 |
| penalty / 10 | 1 | 0.803 | 2 | 0.87 |
| penalty / 10 | 2 | 0.823 | 1 | 0.85 |
| penalty / 10 | 3 | 0.788 | 3 | 0.87 |
| groups of 16 | 0 | 0.879 | 0 | 0.88 |
| groups of 16 | 1 | 0.883 | 0 | 0.89 |
| groups of 16 | 2 | 0.888 | 0 | 0.89 |
| groups of 16 | 3 | 0.883 | 0 | 0.88 |

**One prompt followed, seed 0.** Prompt 30 is the one whose right answer never got furthest: its probability never exceeds 0.104.

- As written, it moved up by 0.01 or more in 16 of its 40 rounds.
- With the penalty ten times smaller, its probability agrees with the as-written run to within 0.005 at all 41 iterates.
- With no penalty, no prompt's probability fell in any round, and prompt 30 ends at 0.98.

**At the start,** the chance that a group contains the right answer is `1 - (15/16)^8 = 0.403` with groups of 8, and 0.644 with groups of 16.

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab03_grpo.py lab03_out

The driver takes about 30 seconds. It checks all sixteen runs against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `grpo.sel` and the figures in [`handouts/`](handouts/).

**There is no live session for this lab,** and no printed report from sel. The program takes its task from outside (`r`, `cs`, `W0` and the constants), and the driver evaluates `curve` and `th` directly. Students who want to run it should run the driver, which is about 100 lines.

[`handouts/grpo_runs.npz`](handouts/grpo_runs.npz) holds what the figures draw, all for seed 0: the reward by round for each variant (`reward_<variant>`), the 32 final probabilities of the right answer, sorted (`final_<variant>`), and prompt 30's probability by round as written, with the smaller penalty and with none (`trace_stuck`, `trace_stuck_tenth`, `trace_stuck_free`). The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: the task and the program

Explain the task: 32 questions, 16 answers each, one right. Nobody tells the policy which. It tries eight answers per question each round and is told which, if any, were right.

Students read the program. Find the policy. Find the group. Find the penalty and say what it compares.

Ask: at the start, how often does a group of 8 contain the right answer? Students compute `1 - (15/16)^8 = 0.403`. More often than not, a round tells a prompt nothing.

### 15 to 30: the number

Run it. Show [`handouts/reward_by_round.png`](handouts/reward_by_round.png), covering the other three curves:

<img src="handouts/reward_by_round.png" width="560" alt="Average reward against round, 0 to 40, for four variants, all starting at 0.06. As written rises steadily to 0.70. Penalty / 10 follows it closely for 15 rounds and ends at 0.78. Groups of 16 rises faster and levels off at 0.88. No penalty rises fastest after round 15 and levels off at 0.98">

Reward 0.06 at the start, 0.70 after 40 rounds. A policy that always answered correctly would score 1.

Ask what 0.70 means. Offer two pictures and take a vote:

- every prompt has the right answer at about 0.70;
- 70% of the prompts are solved and 30% are not.

### 30 to 45: thirty-two prompts

The reward is an average over prompts of the probability of the right answer. So look at the 32 numbers. Show [`handouts/thirty_two_prompts.png`](handouts/thirty_two_prompts.png), as-written curve first:

<img src="handouts/thirty_two_prompts.png" width="560" alt="Final probability of the right answer for the 32 prompts, sorted lowest first, for four variants. As written: three prompts at 0.06 to 0.08, then a jump to 0.56 and a plateau from 0.72 to 0.85. Penalty / 10: the same three at 0.06 to 0.08, then a rise from 0.68 to 0.93. Groups of 16: all between 0.82 and 0.93. No penalty: all between 0.95 and 0.99">

Neither picture was right. Three prompts are at 0.06, 0.06 and 0.08: where they began. The other 29 are between 0.56 and 0.85, most near 0.79.

Two questions for the rest of the session:

1. Why do the learned prompts stop near 0.79 and not near 1?
2. Why are three prompts not learned at all?

Collect guesses for the second. The usual one: their groups never happened to contain the right answer.

Test it with arithmetic. The chance that a group misses is 0.597. The chance of missing 40 rounds in a row is `0.597^40`, about one in a billion. That is not the explanation.

### 45 to 65: one prompt, round by round

Follow prompt 30 through the 40 rounds. Show the right panel of [`handouts/one_prompt.png`](handouts/one_prompt.png), blue curve:

<img src="handouts/one_prompt.png" width="760" alt="Left: prompt 30's probability of the right answer by round. With no penalty it climbs from 0.06 to 0.98, with flat stretches and never a fall. As written it stays between 0.06 and 0.10 throughout, just above a dashed line at 1/16. Right, close up between 0.04 and 0.12: the as-written trace, penalty 0.04, zigzags up and down between 0.06 and 0.104; a dashed trace for penalty 0.004 lies exactly on top of it">

It is not flat. It goes up, 16 times in 40 rounds by 0.01 or more, and each time it comes back down. It was told the right answer again and again and did not keep it.

What pulls it down? In a round whose group has no right answer, the surrogate says nothing. The only term left is the penalty, which pulls toward the start.

Students object: the penalty's weight is 0.04. How can something that small undo a full step?

Test it. Make the penalty ten times smaller. The dashed curve in the same panel: it lies on top. Prompt 30's path agrees to within 0.005 at every round. A term ten times weaker pulls back exactly as hard.

Now remove the penalty. The left panel: prompt 30 climbs to 0.98. Its curve has flat stretches, the rounds that told it nothing, and never falls. In that run no prompt's probability fell in any round.

So for the prompts left behind, what matters is that the penalty is there, not how big it is.

Why would size not matter? Adam, the optimiser on the `via` line, scales each step by the recent size of the gradient. A gradient that is small but alone still produces a full step. That is my reading; the measurement is that a tenfold change in the weight changed nothing here.

A picture to offer: each round, a prompt takes a step up if its group contains the right answer and a step down if not. At 1/16 the chance of a step up is 0.403: less than half, so it drifts down, to the floor. The chance passes one half when the probability passes 0.083. A prompt must get above that by a run of luck; after that, it is more likely to go up than down. Twenty-nine got lucky in 40 rounds.

### 65 to 80: the ceiling, and a remedy

Back to the first question, and the other curves of `thirty_two_prompts.png`.

- Penalty 0.04: learned prompts near 0.79. Penalty 0.004: near 0.87. No penalty: 0.98. The ceiling follows the penalty's size, as one would expect: near the top, surrogate and penalty are both acting, and they balance.

So one term has two effects. One scales with its weight. The other does not.

If the penalty is wanted (it is there to keep the policy near a reference), is there another way to free the stuck prompts? Use the picture: make a step up more likely than a step down from the start. With groups of 16 the chance of a hit at the start is 0.644.

Result: no prompt left behind in any of four seeds, reward 0.88, with the penalty untouched.

A sentence for students:

> I had an explanation, and I tested it three ways: by arithmetic, by changing the term's size, and by removing it. Two of the three overturned what I first thought.

### 80 to 90: exit ticket

Students answer on paper:

1. A policy's average reward is 0.70. Give two very different policies with that average.
2. The penalty's weight was cut tenfold. What changed, and what did not?
3. Why did groups of 16 free the stuck prompts without touching the penalty?

Expected: all prompts at 0.70; or 70% of prompts at 1 and the rest at 0 (the measured policy is nearer the second, with 29 at about 0.79 and 3 at 0.06). The ceiling rose from 0.79 to 0.87 and the reward from 0.70 to 0.78; the same three prompts stayed stuck, on the same path. At the start a group of 16 contains the right answer 64% of the time, so a prompt moves up more often than down from the first round.

---

## 6. What students hand back

One page, using the tables in sections 1 and 3 and the three figures.

1. From `thirty_two_prompts.png`, describe the as-written policy in two numbers, and say why the average, 0.70, describes no prompt.
2. Show by arithmetic that "its groups never contained the right answer" cannot explain a prompt stuck for 40 rounds.
3. From `one_prompt.png`, state what the penalty does to prompt 30, and the evidence that its size does not matter there.
4. State where the penalty's size does matter, with numbers.

**Grading.** For question 1: 29 prompts near 0.79 and 3 at 0.06 to 0.08. For question 2: `0.597^40`, about `1e-9`. For question 3: it moves up 16 times and returns each time; with the penalty at 0.004 the path agrees to 0.005 at every round; with no penalty it climbs to 0.98 and nothing ever falls. For question 4: the ceiling, 0.79, 0.87, 0.98. A student who explains the stuck prompts by bad luck in sampling alone has missed the lab.

---

## 7. Instructor notes

- **"Moved up means the group contained the right answer" is an inference.** The driver does not see the groups; they are drawn inside sel. The grounds: with no right answer in the group the surrogate is exactly zero for that prompt (from the program), and with no penalty no probability ever fell (measured). 16 rises in 40 rounds is consistent with a hit chance between 0.40 and 0.50.
- **The explanation by Adam's step scaling is my reading,** not a measurement. I did not rerun with a different optimiser. What is measured is the agreement of the two paths.
- **The up-and-down picture is a model.** Its threshold, 0.083, is where `1 - (1 - p)^8` passes one half. It fits what the figures show: stuck prompts stay under about 0.10, and groups of 16 leave none behind. It ignores that steps are not all the same size.
- **Stuck is not permanent.** While exploring I ran 120 rounds on seed 0: the last two prompts took off at rounds 69 and 97. That run is not in the driver. Some prompts also fall back: the fourth-lowest as written, at 0.56, is on its way somewhere.
- **The same three prompts** (6, 30 and 31) are not learned with penalty 0.04 and 0.004 on seed 0. On other seeds the counts differ by one or two between the two (4 and 2 on seed 1), because once a prompt is clear of the floor the two runs part.
- **sel's gallery says** the flat rows of its picture are prompts "whose groups never found" the right answer. For this task and these settings the arithmetic of section 5 rules that out; prompt 30 found it about 16 times.
- **Identical on both sel versions,** including the saved arrays byte for byte.
- **The penalty is there for a reason** in the setting this method comes from: the reference is a pretrained model worth staying near. Here the reference is a uniform policy, so removing the penalty costs nothing. The lab's point is how to find out what a term does, not that the term is bad.
- **The driver asserts** that the reward equals the mean probability of the right answer, and that the starting policy scores exactly 1/16.

---

## 8. Checklist

- [ ] The driver runs and prints `all 16 runs match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `grpo.sel` and the figures in `handouts/`.
- [ ] Students have voted on what 0.70 means before `thirty_two_prompts.png` is shown.

---

## 9. The driver

[`lab03_grpo.py`](lab03_grpo.py). It needs only sel (which comes with sellab) and numpy, and reads `handouts/grpo.sel`. It builds the task, runs four variants on four seeds, and follows one prompt. It writes `grpo_runs.npz` into the folder it is given, along with a `summary.md` holding the table of section 3.
