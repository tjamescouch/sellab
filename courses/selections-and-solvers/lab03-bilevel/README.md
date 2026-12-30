# Selections and solvers, lab 03: a selection inside a selection

## Each level reports on its own question, and on the points it was shown

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students who will tune a model: a penalty, a step size, a bandwidth.
**Prerequisites:** [lab 00](../lab00-wells/README.md) to [lab 02](../lab02-chirp/README.md). Least squares.
**Tested against:** sel at commit `b264961` (its main branch) and at `49f054a` (a working checkout), with identical output on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

When one selection sits inside another, there are two answers and two reports. The inner one says the weights were fitted. The outer one says the penalty was chosen. Each is a claim about its own objective, measured on the points that level was given, and neither says anything about points it never saw. The picture that settles what the outer answer is worth is the outer objective drawn against the one number it chose.

Students see this with **a program of four lines**: an inner fit with a penalty, and an outer selection that chooses the penalty.

### Five converged answers

| Outer selection | Chosen penalty | Says | What it shows |
|---|---:|---|---|
| As given: scored on 60 validation points | 71.32 | converged | the lab's reference answer |
| Started at 100000 | 100000 | converged, with a note that a neighbouring point is lower | a flat stretch passes the test for a minimum; sel's own note catches it |
| Scored on the training points | 0 | converged in 0 iterations | the wrong points give a confident, useless answer |
| Scored on the first 30 validation points | 52.14 | converged | the answer moves with the points |
| Scored on the last 30 | 140.89 | converged | and by a factor of nearly three |

### Teaching objective in one sentence

Students should leave able to say, for a nested problem, which level made which claim on which data, and in the habit of drawing the outer objective before trusting the number it chose.

---

## 2. The source

Included in [`handouts/hypertune.sel`](handouts/hypertune.sel), with its data in [`handouts/ridge_data.npz`](handouts/ridge_data.npz) (the driver writes both). The last four lines are `hypertune.sel` from sel's gallery; the first four read the data, which the driver makes by the gallery's recipe.

```math
\begin{aligned}
R(l)&=\arg\min_{w\in\mathbb R^5}\ \lVert\mathit{ytr}-\mathit{Xtr}\,w\rVert^2+l\,\lVert w\rVert^2 \\
\mathrm{tune}&=\arg\min_{l\ge0}\ \lVert\mathit{yva}-\mathit{Xva}\,R(l)\rVert^2
\end{aligned}
```

```sel
Xtr = npz("ridge_data.npz", "Xtr")
ytr = npz("ridge_data.npz", "ytr")
Xva = npz("ridge_data.npz", "Xva")
yva = npz("ridge_data.npz", "yva")

R(l) = @[w: [5]] ||ytr - Xtr w||^2 + l ||w||^2
R via newton

tune = @[l >= 0] ||yva - Xva R(l)||^2
tune via lbfgs
```

```math
\begin{aligned}
R(\lambda)&=\arg\min_{w\in\mathbb{R}^5}\ \lVert y_{\mathrm{tr}}-X_{\mathrm{tr}}\,w\rVert^2+\lambda\,\lVert w\rVert^2\\[4pt]
\text{tune}&=\arg\min_{\lambda\ge 0}\ \lVert y_{\mathrm{va}}-X_{\mathrm{va}}\,R(\lambda)\rVert^2
\end{aligned}
```

Things to know before class:

- **`R(l)` is a selection with a parameter.** For each penalty `l` it is the five weights that best fit the 24 training points, with `l` charged against their size.
- **`tune` uses `R(l)` as if it were a formula.** Its unknown is the single number `l`; its objective is the error of the inner answer on 60 other points.
- **Each level has its own method line.** `R via newton`, `tune via lbfgs`.
- **`l >= 0` is a bound,** not a preference. The outer answer may sit on it.
- **The data are made, so the truth is known:** five true weights, and every `y` is the true prediction plus noise of standard deviation 1.5. The driver also draws 2000 fresh points by the same recipe, which the program never sees. Students are not told any of this until minute 55.

---

## 3. Measured results

Produced by the driver in section 9. The last two columns use what the program never saw: the 2000 fresh points and the true weights.

| Solve | What changed | Chosen `l` | Outer objective | Says | Error on 2000 fresh points | Distance to the true weights |
|---|---|---:|---:|---|---:|---:|
| `tune` | as given | 71.32 | 209.693 | converged | 2.484 | 0.643 |
| `far` | start `l: 100000.0` | 100000 | 216.762 | converged, not certified | 2.744 | 0.861 |
| `train` | the training points in the outer selection | 0 | 30.556 | converged | 3.443 | 1.040 |
| `half_a` | the first 30 validation points | 52.14 | 129.553 | converged | 2.454 | 0.603 |
| `half_b` | the last 30 validation points | 140.89 | 79.378 | converged | 2.567 | 0.725 |

Outer objectives are sums of squares over different numbers of points and are not comparable between rows. Errors on the fresh points are means and are.

**On the fresh points,** over a grid of 281 penalties from 0.01 to 100000, the lowest error is 2.437, at `l = 35.5`. The penalty chosen as given costs 2.484. No penalty at all costs 3.443, and a penalty so large that the weights are nearly zero costs 2.744: with these 24 points, the unpenalised fit predicts worse than predicting nothing.

What sel prints for the program as given ([`handouts/tune.witness.txt`](handouts/tune.witness.txt)):

```text
argmin tune: objective 209.693 via lbfgs
  converged in 15 iterations, gradient norm 7.13e-09
  inner argmin R: via newton, converged in 2 iterations, gradient norm 2.62e-14
  l = 71.3212
  note: local search; convexity is not checked, so this may be a local optimum; gradients pass through inner selections by implicit differentiation; the simple bounds are enforced by L-BFGS-B projection
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab03_bilevel.py lab03_out

The driver takes about 10 seconds. It checks all five results and the fresh-point errors against pinned values, and that sel's inner answer is the closed-form ridge solution. If it fails, update this document before teaching.

**Students** need only the handouts: `hypertune.sel`, the four variant sources (`far.sel`, `train.sel`, `half_a.sel`, `half_b.sel`), the five `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** students open `sellab` inside this lab directory:

```text
sel> :load handouts/hypertune.sel
sel> tune
sel> R(l)
sel> tune via lbfgs start l: 100000.0
sel> tune
```

[`handouts/ridge_runs.npz`](handouts/ridge_runs.npz) holds what the figures draw: the grid of penalties `l`, the mean squared error of the inner fit on each set of points along it (`mse_train`, `mse_val`, `mse_half_a`, `mse_half_b`, `mse_fresh`), and each chosen penalty with its error (`chosen_tune` and so on, `best_fresh`). The curves are computed by the driver in numpy from the closed-form ridge solution.

---

## 5. The 90 minutes

### 0 to 10: read the source

Walk through `hypertune.sel`. Students identify the two selections, the unknown of each, and the data each one reads. Have them say aloud which points the inner selection never sees, and which the outer never sees.

### 10 to 20: one answer, two reports

Run `tune`, or hand out its answer. Have a student read the two lines that say `converged`:

    converged in 15 iterations, gradient norm 7.13e-09
    inner argmin R: via newton, converged in 2 iterations, gradient norm 2.62e-14

Ask what each is a claim about. The second: at the chosen `l`, the weights minimise the penalised training error. The first: the validation error is flat in `l` there. Then the note's opening: "local search; convexity is not checked, so this may be a local optimum". Ask which level that is about.

### 20 to 35: the picture

The outer problem has one unknown, so its objective can be drawn as a curve. Before showing it, students sketch what they expect the error on the training points and the error on the validation points to do as `l` grows from nothing to very large.

Show [`handouts/two_errors.png`](handouts/two_errors.png):

<img src="handouts/two_errors.png" width="760" alt="Left: mean squared error of the inner fit against the penalty on a log axis. On the 24 training points it starts at 1.27 and only rises, levelling off near 3.4. On the 60 validation points it starts at 4.8, falls to a shallow minimum of 3.5 near l = 71, marked, and rises slightly to a flat stretch at 3.6, where a second mark sits at l = 100000. Right: a close view of the validation curve: a clear dip at 71 and a flat shelf from about 10000 onward">

The training error only rises: any penalty makes the fit to the training points worse. The validation error falls, turns, and rises a little to a flat shelf.

Two things to draw out:

- **The minimum is shallow.** From the dip to the shelf is 3.49 to 3.61. The outer answer is a choice between nearly equal alternatives, and its many printed digits (`71.3212`) say nothing about that.
- **The shelf is nearly flat.** Ask what lab 00 says about a solver started out there.

### 35 to 50: two ways to get a confident wrong penalty

**Start on the shelf.** Hand out the answer started at `l = 100000`:

```text
argmin tune: objective 216.762 via lbfgs
  converged in 1 iterations, gradient norm 1.35e-07
  inner argmin R: via newton, converged in 2 iterations, gradient norm 1.95e-14
  l = 100000
  note: local search; convexity is not checked, so this may be a local optimum; a feasible point next to this one has objective 216.761952 against 216.762089 here, so this is not a local optimum -- the tests passed on a tolerance (check the objective's units or scale) or at a flat point; try another start or rescale; ...
```

It says `converged`, and then its own note takes the word back: a neighbouring point is lower, in the sixth figure. Have students find the two numbers and subtract them. This is the first answer in the course whose first line and note disagree, and the note is the one to believe.

**Score on the wrong points.** Change the outer objective to use the training points. Students predict the chosen `l` from the left panel before seeing it. The answer: `l = 0`, `converged in 0 iterations`. The curve only rises, so the best penalty is none, and the solver is right about that. Nothing in the report says the question was a poor one.

### 50 to 65: the answer moves with the points

Score on the first 30 validation points, then on the last 30:

| Validation points | Chosen `l` |
|---|---:|
| the first 30 | 52.14 |
| all 60 | 71.32 |
| the last 30 | 140.89 |

Show [`handouts/which_points.png`](handouts/which_points.png):

<img src="handouts/which_points.png" width="760" alt="Left: the validation error against the penalty for the first 30 points, the last 30 and all 60. The three curves have the same shape at different heights, each with a shallow minimum, marked at 52, 141 and 71. Right: the error on 2000 fresh points against the penalty: 3.44 with no penalty, a minimum of 2.44 at l = 35.5, marked, and 2.74 on the shelf at large penalties">

Three converged answers, spread over a factor of nearly three. Each is the minimum of its own curve.

Now tell the class how the data were made, and show the right panel: the error on 2000 fresh points. Its minimum is at `l = 35.5`, lower than any of the three. Read off the cost of each choice:

| Penalty | Error on fresh points |
|---|---:|
| 0, chosen on the training points | 3.443 |
| 71.32, chosen on all 60 | 2.484 |
| 35.5, the best on the grid | 2.437 |
| 100000, where the far start stayed | 2.744 |

Choosing on 60 validation points costs 2% against the best available. Choosing on the training points costs 41%, and is worse than the shelf.

A sentence for students:

> The outer answer is the best penalty for the points it was scored on. How far that is from the best penalty is not something it can report.

### 65 to 80: which level, which claim

Put the five answers side by side. For each, students fill in a row: which level's claim is sound, which question was the wrong one to ask, and what would have shown it.

| | Inner claim | Outer claim | What was wrong | What showed it |
|---|---|---|---|---|
| `tune` | sound | sound | nothing | |
| `far` | sound | withdrawn by its note | the start | the note; the curve |
| `train` | sound | sound | the question | the curve; fresh points |
| `half_a`, `half_b` | sound | sound | too few points to pin `l` down | each other |

The inner claim is sound in every row. Ask what that is worth.

### 80 to 90: exit ticket

Students answer on paper:

1. In `tune`'s answer, two lines say `converged`. State what each claims, in one sentence each.
2. The answer started at 100000 says `converged`. Give the evidence, from the answer itself, that it is not a minimum.
3. `l` is reported as `71.3212`. How many of those digits would you quote, and why?

Expected: the inner line says the weights minimise the penalised training error at that `l`; the outer says the validation error is stationary in `l`. The note gives a neighbouring point with objective 216.761952 against 216.762089. For the third: one digit at most, or "between 50 and 150": two halves of the same validation set gave 52 and 141.

---

## 6. What students hand back

One page, using the table in section 3 and both figures.

1. The outer selection scored on the training points converged in 0 iterations at `l = 0`. Explain from the left panel of `two_errors.png` why no other answer was possible, and why the program as given does not have this problem.
2. The far start's first line says `converged` and its note says "this is not a local optimum". Explain how both can be printed about one point. Use the right panel of `two_errors.png`.
3. Rank the five answers by their error on the fresh points. Then say which of those rankings a student in class, without the fresh points, could have predicted, and from what.
4. Your own model has a penalty to tune and you have 200 measurements in all. Describe how you would split them, and one check on the chosen penalty that needs no fresh data.

**Grading.** For question 2, look for the flat shelf: the gradient there is small enough to pass a tolerance without being zero. For question 3: the ranking is `half_a`, `tune`, `half_b`, `far`, `train`; a student could have predicted that `train` and `far` are poor (from the curve) and could not have ranked the other three. For question 4, any split with separate points for the two levels, and for the check, choosing on two halves and comparing, or drawing the curve and looking at how shallow it is. A student who treats the inner `converged` as evidence for the outer answer has missed the lab.

---

## 7. Instructor notes

- **`half_a` beats `tune` on the fresh points** (2.454 against 2.484) with half the validation data. That is luck: its curve happens to turn nearer 35.5. Do not let it become a lesson that fewer points are better; `half_b`, with the other half, is the worst of the three.
- **The best penalty on fresh points is the best on a grid** of 281 values, every fortieth of a decade. The true optimum for this training set lies near it; I did not solve for it.
- **"2000 fresh points" is one draw.** The error figures in the last columns would move a little with another. I did not measure by how much.
- **Why the far start is `converged` and not certified.** sel's stopping test passed on a tolerance; its check afterwards found a lower neighbour and said so in the note. The handout gives the note in full. In the driver this row is pinned as converged `True`, certified `False`.
- **The unpenalised fit is worse than no fit** on fresh points (3.443 against 2.744 on the shelf). That is a property of this data: 24 noisy points for five weights, noise 1.5. It is a good surprise for minute 55 and should not be generalised.
- **The curves are numpy's, the answers are sel's.** The driver checks they meet: at each chosen `l`, sel's inner weights equal the closed-form ridge solution to `1e-8`, and sel's outer objective equals the numpy error to `1e-6`.
- **Output is identical on the two sel versions tested,** file for file. This lab's objectives print no sum-of-squares clause on either.

---

## 8. Checklist

- [ ] The driver runs and prints `all 5 results match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: the five sources, `ridge_data.npz`, the five `*.witness.txt` files, and the figures in `handouts/`.
- [ ] Students have sketched both error curves before `two_errors.png` is shown.
- [ ] How the data were made, and the fresh points, are held back until minute 55.

---

## 9. The driver

[`lab03_bilevel.py`](lab03_bilevel.py). It needs only sel (which comes with sellab) and numpy. It makes the data, writes the source and its four variants, one file per solve holding what sel printed, and `ridge_runs.npz` into the folder it is given, along with a `summary.md` holding the table of section 3.
