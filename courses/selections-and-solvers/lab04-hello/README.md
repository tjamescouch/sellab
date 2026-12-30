# Selections and solvers, lab 04: four thousand unknowns

## When the landscape cannot be drawn, find something else to check against

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students who will train a model.
**Prerequisites:** [lab 00](../lab00-wells/README.md) to [lab 03](../lab03-bilevel/README.md). Logarithms and probabilities.
**Tested against:** sel at commit `b264961` (its main branch) and at `49f054a` (a working checkout), with identical output on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

Every earlier lab ended at a picture of the landscape. This one has 4225 unknowns, and there is no picture. The reading of the answer does not change: `ran 3000 steps` is still a report of effort, and the questions are still whether it arrived, whether more steps would help, and whether the objective was the right one. What changes is where the evidence comes from. Here it comes from three things that can be computed without the solver: a floor the objective cannot go below, the answer compared against a direct count, and points held back from the fit.

Students see this with **a twelve-line program**: a table that predicts the next character of a text from the current one.

### What stands in for the picture

| Question from an earlier lab | What answers it here | Measured |
|---|---|---|
| Did it arrive? (lab 01) | the floor, found by counting pairs | 2.4613 after 3000 steps, against a floor of 2.4519 |
| Would more steps help? (lab 01) | the same, at seven budgets | no closer than 0.008 at any budget from 1000 to 30000 |
| Is the answer what it should be? (lab 02) | rows of the table against the counts | after `t`: `h` 0.317 in the table, 0.341 counted |
| Was it the right objective? (labs 02, 03) | the held-out tenth | 187 held-out pairs never occur in training; the table's surprise at them rises from 4.8 to 19.6 nats as the budget grows |

### Teaching objective in one sentence

Students should leave able to name, for a problem too large to draw, a check that does not depend on the solver that produced the answer.

---

## 2. The source

Included in [`handouts/shakespeare.sel`](handouts/shakespeare.sel) (the driver also writes it for you). It is `shakespeare.sel` from sel's gallery, less the line at its end that draws its picture.

```math
\begin{aligned}
\mathrm{fit}&=\arg\min_{W_t\in\mathbb R^{V\times V}}\ \mathbb E_{(x,y)\sim D_{\mathrm{tr}}}\ \mathrm{xent}\big(\mathrm{model}(x),\,y\big),\qquad \mathrm{model}(c)=(W_t)_c \\
\mathrm{loss}&=\mathbb E_{(x,y)\sim D_{\mathrm{te}}}\ \mathrm{xent}\big(\mathrm{model}(x),\,y\big)
\end{aligned}
```

```sel
C     = corpus("tinyshakespeare")
V     = vocab(C)
D     = windows(C, 1)
Dtr   = train(D, 0.9)
Dte   = test(D, 0.9)

bigram(v) ? Wt[v, v] = \c. Wt[c]
model = bigram(V)

fit   = @ E[(x, y) ~ Dtr] xent(model x, y)
fit   via adam(0.05, 3000) batch 1024

loss  = E[(x, y) ~ Dte] xent(model x, y)
```

```math
\begin{aligned}
\text{fit}&=\arg\min_{W\in\mathbb{R}^{65\times 65}}\ \mathbb{E}_{(x,y)\sim D_{\mathrm{tr}}}\big[-\log \mathrm{softmax}(W_x)_y\big]\\[4pt]
\text{loss}&=\mathbb{E}_{(x,y)\sim D_{\mathrm{te}}}\big[-\log \mathrm{softmax}(W_x)_y\big]
\end{aligned}
```

Things to know before class:

- **The text has 65 distinct characters and 1,115,394 in all.** `windows(C, 1)` makes every pair of neighbouring characters an example: the first is `x`, the second is `y`.
- **The first nine tenths are for fitting, the last tenth is held back.** 1,003,853 pairs and 111,539.
- **`bigram(v) ? Wt[v, v]` declares the unknowns:** a table of 65 by 65 numbers, 4225 in all. Row `c` holds the scores for what follows character `c`.
- **`xent` is the surprise at the right answer:** minus the logarithm of the probability the row gives to the character that actually came next. Guessing all 65 equally likely scores `ln 65 = 4.174`.
- **`fit` has no bound and no start line.** `adam(0.05, 3000) batch 1024` takes 3000 steps, each on 1024 pairs drawn at random.

---

## 3. Measured results

Produced by the driver in section 9. All values are in nats per character.

| Steps | Training | Held-out | Above the floor | Gradient norm | Surprise on the 187 unseen pairs | Says |
|---:|---:|---:|---:|---:|---:|---|
| 30 | 2.895 | 2.909 | 0.4434 | 4.3e-2 | 4.78 | ran 30 steps |
| 100 | 2.505 | 2.530 | 0.0532 | 6.1e-3 | 6.32 | ran 100 steps |
| 300 | 2.469 | 2.498 | 0.0170 | 5.5e-3 | 7.79 | ran 300 steps |
| 1000 | 2.461 | 2.495 | 0.0092 | 6.0e-3 | 9.60 | ran 1000 steps |
| 3000, as given | 2.461 | 2.498 | 0.0094 | 6.9e-3 | 11.57 | ran 3000 steps |
| 10000 | 2.460 | 2.496 | 0.0082 | 6.3e-3 | 15.35 | ran 10000 steps |
| 30000 | 2.460 | 2.508 | 0.0083 | 6.3e-3 | 19.57 | ran 30000 steps |
| counting, no solver | 2.4519 | infinite | 0 | | infinite | |

**The floor.** For this model the best possible row for a character is the fraction of times each other character followed it. Counting the 1,003,853 training pairs gives those fractions directly, and the surprise they score, 2.4519, is the lowest the objective can approach. No table of finite numbers reaches it: 2845 of the 4225 cells are for pairs that never occur in the training part, and matching a fraction of zero needs a score of minus infinity.

**The unseen pairs.** 187 of the 111,539 held-out pairs, 23 distinct ones, never occur in the training part. Most are capitals in speakers' names: `EB` 42 times, `FE` 10, `DR` 8. The counted table gives each of them probability zero, so its held-out surprise is infinite.

**Two rows at 3000 steps.** After `t` (60,384 times in the training part): `h` 0.317 in the table against 0.341 counted, a space 0.267 against 0.246; the largest difference in the row is 0.024. After `q` (563 times): `u` 0.999 against 1.000 counted; every `q` in the training part is followed by `u`.

What sel prints for the program as given ([`handouts/fit_3000.witness.txt`](handouts/fit_3000.witness.txt); the driver adds the last line, the value of `loss`):

```text
fit   via adam(0.05, 3000) batch 1024

argmin fit: objective 2.46133 via adam(0.05, 3000)
  ran 3000 steps, gradient norm 6.86e-03
  bigram0.Wt = array(65, 65)
  note: stochastic: fresh noise every step and minibatches of 1024; objective and gradient norm are measured on the full data with fixed noise
loss = 2.4982
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab04_hello.py lab04_out

The first run fetches the text (`tinyshakespeare`, about 1.1 MB, from the address sel names for it) and keeps a copy; after that the driver takes about 20 seconds. It checks all seven results and the counts against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `shakespeare.sel`, the seven `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** students open `sellab` inside this lab directory (their first run fetches the text too):

```text
sel> :load handouts/shakespeare.sel
sel> fit
sel> loss
sel> fit   via adam(0.05, 300) batch 1024
sel> fit
sel> loss
```

[`handouts/hello_runs.npz`](handouts/hello_runs.npz) holds what the figures draw: `budget`, and along it `train`, `held`, `gap`, `floor` and `unseen`; and for the rows after `t` and after `q` at 3000 steps, the table's probabilities and the counted ones (`row_t_model`, `row_t_counted` and so on). The figures read only this file, so they replay without the text.

---

## 5. The 90 minutes

### 0 to 10: read the source

Walk through `shakespeare.sel`. Students identify the data, the unknowns and how many there are, the objective, and the method line. Ask what lab 00's picture would need here. (A page with 4225 axes.)

### 10 to 20: the answer as given

Run `fit` and `loss`, or hand out the answer. `ran 3000 steps`, gradient norm `6.86e-03`, objective 2.461, held-out 2.498.

Ask the lab 01 questions, in order, and let the class find that it cannot answer them:

- Has it arrived? The gradient is not small and not large. Compared with what?
- Is 2.461 good? It beats `ln 65 = 4.174`. How much lower could it go?

Collect proposals for what would settle it. Do not give the floor yet.

### 20 to 35: a floor without a solver

Ask what the best possible row of the table is, for one character. Lead the class to it: if `t` is followed by `h` a third of the time, the row that is least surprised on average says so. The best table is the table of fractions, and fractions can be counted.

Give the counted floor: **2.4519**. The trained table stands at 2.4613, above it by 0.0094.

A sentence for students:

> You cannot see the bottom of the valley, but for this objective you can compute how deep it is.

Then the catch. Ask what score a cell needs so that its probability is exactly zero. No finite number will do, and 2845 of the 4225 cells are for pairs that never occur. This objective has no minimiser to converge to: the floor is approached and never reached. Ask what `converged` could even mean here, and what a certifying method from lab 00 would report.

### 35 to 50: more steps

Students predict, from lab 01: with ten times the steps, does the gap of 0.0094 close?

Show the left panel of [`handouts/more_steps.png`](handouts/more_steps.png):

<img src="handouts/more_steps.png" width="760" alt="Left: surprise per character against the step budget on a log axis. The training curve falls steeply to 2.461 by 1000 steps and stays flat there to 30000, above a dashed floor at 2.452. The held-out curve follows it down to 2.495 at 1000 steps, stays near there, and turns up to 2.508 at 30000. Right: the surprise on the 187 held-out pairs never seen in training, rising steadily from under 5 at 30 steps to nearly 20 at 30000">

The training curve drops to 2.461 by 1000 steps and stays: 0.0092, 0.0094, 0.0082, 0.0083 above the floor. Thirty times the steps bought a thousandth of a nat. The gradient norm is `6e-03` at every budget from 100 up.

Connect it to lab 01's sign rule: a method whose steps do not shrink settles into a band around the bottom and stays there. Here the steps are also taken on 1024 pairs at a time, so each one points a little wrong. Ask what would have to change for the gap to close. (Smaller steps towards the end, or larger batches.)

### 50 to 65: the answer against the counts

Show [`handouts/two_rows.png`](handouts/two_rows.png):

<img src="handouts/two_rows.png" width="760" alt="Two panels of probability against the next character, numbered 0 to 64, with the counted fractions as a line and the trained table as dots. After t: peaks at character 46 (h, 0.34 counted) and character 1 (space, 0.25), with the dots close to the line and slightly off at the two peaks. After q: a single spike of 1.0 at character 59 (u), dots on the line">

This is lab 02's move: compare the answer with something it should equal. After `t`, the table says `h` 0.317 where the count says 0.341. After `q`, the table says `u` 0.999, and the count says exactly 1: all 563 times.

Ask which row is "more converged", and why the 0.0094 gap is spread the way it is. Then ask what the table says should follow `q` the other 0.001 of the time, and whether that is a flaw.

### 65 to 80: the wrong floor

Now the held-out tenth. Put up the two columns:

| Steps | Training | Held-out |
|---:|---:|---:|
| 1000 | 2.461 | 2.495 |
| 30000 | 2.460 | 2.508 |

Training improved by one thousandth of a nat; held-out got worse by thirteen thousandths. Ask where the damage is.

Show the right panel of `more_steps.png`. 187 of the held-out pairs never occur in the training part: `EB`, `FE`, `DR`, capitals in speakers' names. The table's surprise at them climbs with every budget, 4.8, 6.3, 7.8, 9.6, 11.6, 15.4, 19.6 nats, and has not levelled off. A surprise of 19.6 is a probability of about three in a billion.

Then the last row of the table in section 3. The counted table, the one at the floor, gives those pairs probability zero. Its held-out surprise is infinite.

> The floor of the training objective is the worst possible answer on the held-out tenth. Every step towards it after about 1000 was a step away from what the model was for.

Ask what lab 03 would call the two sets of pairs, and what number it would have tuned.

### 80 to 90: exit ticket

Students answer on paper:

1. An answer for a model with a million unknowns reads `ran 50000 steps, gradient norm 2e-03`. Name two things you could compute, without the solver, to judge it.
2. In this lab the training objective had a floor that could be counted. Say why reaching it would have been a mistake.
3. Which of this lab's checks would still be available for a model whose floor cannot be computed?

Expected: any two of a bound on the objective, the answer compared with a direct calculation on some part of the problem, and the loss on held-out points. For the second: the table at the floor gives probability zero to pairs that do occur in the held-out tenth. For the third: held-out points, and runs at several budgets.

---

## 6. What students hand back

One page, using the table in section 3 and both figures.

1. State what the answer as given claims, and what it does not. Quote the line.
2. The gap to the floor is 0.0092 at 1000 steps and 0.0083 at 30000. Explain why more steps did not close it, with reference to lab 01.
3. Held-out surprise is lowest at 1000 steps. A colleague proposes stopping there in future. What have they used the held-out tenth for, and what can it no longer tell them? Use lab 03.
4. For a problem in your own field with more unknowns than can be drawn, name a quantity that plays the part of the counted floor, or say why there is none and what you would use in its place.

**Grading.** For question 3: they have chosen a number (the budget) on the held-out points, which makes those points the outer level's data; the held-out figure at that budget is now optimistic, and a third set is needed. Grade question 4 on whether the proposed check is independent of the solver. A student who offers "run it longer and see if the loss still falls" has a check from lab 01, which is acceptable; a student who offers "the solver said it finished" has not understood the course.

---

## 7. Instructor notes

- **This lab's pins are to three decimal places,** looser than the other labs'. The training draws its batches from a seeded generator and gave identical output, file for file, in three runs on the two sel versions named above, on one machine. I did not run it on another machine or operating system, and floating-point differences there could move the fourth place.
- **"No closer than 0.008" is seven budgets with one seed.** The four gaps from 1000 steps up are 0.0092, 0.0094, 0.0082 and 0.0083; they are not monotone, and I would not read a trend into them.
- **Why the gap does not close was not isolated.** The guide offers fixed step size and batch noise as the reasons, by analogy with lab 01. I did not run a full-batch or decaying-step variant to confirm either.
- **Held-out surprise is lowest at 1000 steps among the seven budgets tried.** The values from 300 to 10000 are within 0.004 of one another; only the rise at 30000 is clear.
- **The floor's claim is exact for this model and no other.** It depends on each row of the table being free to match its own fractions. The MLP in the same gallery folder (`shakespeare_mlp.sel`) has no such floor, which is the point of exit question 3.
- **The unseen-pair examples (`EB`, `FE`, `DR`) were counted in an exploratory run** that reproduced the driver's totals (187 pairs, 23 distinct). The driver pins the totals and not the examples.
- **The note about noise is accurate here.** Unlike labs 00 and 01, this program does draw random batches.
- **The text is fetched from the network on first use.** In a room without access, run the driver beforehand on each machine, or use the handouts only.

---

## 8. Checklist

- [ ] The driver runs and prints `all 7 results match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `shakespeare.sel`, the seven `*.witness.txt` files, and the figures in `handouts/`.
- [ ] The floor is not given before the class has proposed its own checks.
- [ ] The right-hand panel of `more_steps.png` is held back until minute 65.

---

## 9. The driver

[`lab04_hello.py`](lab04_hello.py). It needs only sel (which comes with sellab) and numpy, and the text, which sel fetches once. It writes the source, one file per budget holding what sel printed, and `hello_runs.npz` into the folder it is given, along with a `summary.md` holding the table of section 3.
