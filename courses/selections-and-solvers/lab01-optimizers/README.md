# Selections and solvers, lab 01: five hundred steps

## A method that ran its steps has made no claim

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students who will use an optimiser in their own work.
**Prerequisites:** [lab 00](../lab00-wells/README.md). Students know what `converged` claims.
**Tested against:** sel at commit `49f054a` (a working checkout) and at `b264961` (its main branch), with the same numbers on both and one difference in wording, given in the instructor notes; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

Lab 00 had many valleys, and answers that said `converged` in the wrong one. This lab has one valley and one minimum, and answers that say something weaker: `ran 500 steps`. That is a report of effort. Where the method stood when its steps ran out depends on the rule, and the answer does not say whether it had arrived. It does print the gradient there, and a picture of the path says the rest.

Students see this with **one program** in which three update rules are written out in a line each. Each runs 500 steps from the same start.

### Three ways to have run 500 steps

| What happened | The gradient where it stood | Given more steps | Where students see it |
|---|---:|---|---|
| Not there yet | 2.2 | arrives: 1.9e-9 after 32000 | plain descent |
| There | 1.2e-3 | 2.0e-13 after 2000 | momentum |
| Going round a loop | 4.9 | still 4.9 after 32000 | a step along the sign of the gradient |

All three answers read `ran 500 steps`. None says `converged`, and none says `NOT converged`.

### Teaching objective in one sentence

Students should leave able to tell "has not arrived" from "will not arrive" from "has arrived" for a method that stops on a budget, using the gradient the answer prints and the path the method took.

---

## 2. The source

Included in [`handouts/optimizers.sel`](handouts/optimizers.sel) (the driver also writes it for you). It is `optimizers.sel` from sel's gallery, unchanged.

```math
\begin{aligned}
\mathrm{fit}&=\arg\min_{p\in\mathbb R^2}\ \mathrm{lo}(p),\qquad \mathrm{lo}(p)=(1-p_0)^2+100\,(p_1-p_0^2)^2,\qquad g=\nabla\mathrm{lo} \\
\mathit{xg}_k&=\mathit{xg}_{k-1}-0.0015\,g(\mathit{xg}_{k-1}) \\
\mathit{xm}_k&=\mathit{xm}_{k-1}-0.0015\,\big(0.95\,\mathit{mm}_{k-1}+g(\mathit{xm}_{k-1})\big),\qquad \mathit{mm}_k=0.95\,\mathit{mm}_{k-1}+g(\mathit{xm}_{k-1}) \\
\mathit{xs}_k&=\mathit{xs}_{k-1}-0.01\,\mathrm{sign}\big(0.9\,\mathit{ms}_{k-1}+g(\mathit{xs}_{k-1})\big),\qquad \mathit{ms}_k=0.9\,\mathit{ms}_{k-1}+g(\mathit{xs}_{k-1}) \\
\mathit{xg}_0&=\mathit{xm}_0=\mathit{xs}_0=\mathit{p0},\qquad \mathit{mm}_0=\mathit{ms}_0=0,\qquad k=0,\dots,500
\end{aligned}
```

```sel
p0 = [-1.5, 1.8]

lo(p) = (1 - p[0])^2 + 100 (p[1] - p[0]^2)^2
g(p)  = '[p] lo(p)

gd(x, gr)     = x - 0.0015 gr
mom(x, gr, m) = (x - 0.0015 (0.95 m + gr), 0.95 m + gr)
sgn(x, gr, m) = (x - 0.01 sign(0.9 m + gr), 0.9 m + gr)

fit = @[p: [2]] lo(p)
fit via rule(mom) steps 500 start p: p0

xg[k: 0..500] = xg[k-1] - 0.0015 g(xg[k-1])
xg[0] = p0

xm[k: 0..500] = xm[k-1] - 0.0015 (0.95 mm[k-1] + g(xm[k-1]))
mm[k: 0..500] = 0.95 mm[k-1] + g(xm[k-1])
xm[0] = p0
mm[0] = [0.0, 0.0]

xs[k: 0..500] = xs[k-1] - 0.01 sign(0.9 ms[k-1] + g(xs[k-1]))
ms[k: 0..500] = 0.9 ms[k-1] + g(xs[k-1])
xs[0] = p0
ms[0] = [0.0, 0.0]

picture = xm
```

```math
\begin{aligned}
\ell(p)&=(1-p_0)^2+100\,(p_1-p_0^2)^2,\qquad g(p)=\nabla_p\,\ell(p),\qquad
\text{fit}=\arg\min_{p\in\mathbb{R}^2}\ \ell(p)\\[4pt]
\text{plain descent:}\quad x_k&=x_{k-1}-0.0015\,g(x_{k-1})\\
\text{momentum:}\quad m_k&=0.95\,m_{k-1}+g(x_{k-1}),\qquad x_k=x_{k-1}-0.0015\,m_k\\
\text{sign:}\quad m_k&=0.9\,m_{k-1}+g(x_{k-1}),\qquad x_k=x_{k-1}-0.01\,\mathrm{sign}(m_k)
\end{aligned}
```

Things to know before class:

- **`lo` is a curved valley with one minimum, at `(1, 1)`, where it is zero.** There is no second valley to fall into. Whatever goes wrong in this lab is not lab 00's problem.
- **`g(p) = '[p] lo(p)` is the gradient**, taken by sel from `lo`.
- **Each rule is one line.** `gd` takes a point and a gradient and returns the next point. `mom` and `sgn` also carry a memory `m` and return the pair.
- **`fit via rule(mom) steps 500`** hands the rule to the solver and says how many times to apply it. Nothing in that line says when to stop for any other reason.
- **The recurrences `xg`, `xm`, `xs` are the same three rules, written out step by step,** so that the whole path can be drawn. The driver checks that each ends exactly where the solver's answer is.

---

## 3. Measured results

Produced by the driver in section 9.

| Rule | Steps | Stood at | `lo` there | Gradient norm there | Says |
|---|---:|---|---:|---:|---|
| `rule(gd)`, plain descent | 500 | `(-0.436, 0.197)` | 2.1 | 2.2 | ran 500 steps |
| | 2000 | `(0.825, 0.679)` | 3.1e-2 | 1.8e-1 | ran 2000 steps |
| | 8000 | `(0.996, 0.993)` | 1.4e-5 | 3.3e-3 | ran 8000 steps |
| | 32000 | `(1.000, 1.000)` | 4.4e-18 | 1.9e-9 | ran 32000 steps |
| `rule(mom)`, momentum | 500 | `(1.000, 1.000)` | 7.4e-10 | 1.2e-3 | ran 500 steps |
| | 2000 | `(1.000, 1.000)` | 0 | 2.0e-13 | ran 2000 steps |
| | 8000 | `(1.000, 1.000)` | 0 | 2.0e-13 | ran 8000 steps |
| | 32000 | `(1.000, 1.000)` | 0 | 9.9e-14 | ran 32000 steps |
| `rule(sgn)`, sign of the gradient | 500 | `(0.740, 0.560)` | 8.3e-2 | 4.9 | ran 500 steps |
| | 2000 | `(0.740, 0.560)` | 8.3e-2 | 4.9 | ran 2000 steps |
| | 8000 | `(0.740, 0.560)` | 8.3e-2 | 4.9 | ran 8000 steps |
| | 32000 | `(0.740, 0.560)` | 8.3e-2 | 4.9 | ran 32000 steps |
| | 505 | `(0.730, 0.570)` | 2.1e-1 | 14 | ran 505 steps |
| `lbfgs` | its own: 43 | `(1.000, 1.000)` | 0 | 9.9e-10 | converged |

An objective printed as 0 was below `1e-20`, which is rounding.

**The sign rule's loop.** Its path ends going round four points in six steps: `(0.74, 0.56)`, `(0.75, 0.55)`, `(0.76, 0.54)`, `(0.75, 0.55)`, `(0.74, 0.56)`, `(0.73, 0.57)`, and round again. The values of `lo` there are 0.083, 0.078, 0.199 and 0.211. The four budgets in the table are each two more than a multiple of six, so each catches the loop at the same point; that is why those four rows are identical. 505 steps catch it at the worst of the four.

What sel prints for the program as given ([`handouts/fit_mom_500.witness.txt`](handouts/fit_mom_500.witness.txt)):

```text
fit via rule(mom) steps 500 start p: p0

argmin fit: objective 7.44071e-10 via rule(mom)
  ran 500 steps, gradient norm 1.20e-03
  p = [1.00001, 1.00001]
  note: stochastic: fresh noise every step; objective and gradient norm are measured on the full data with fixed noise
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab01_optimizers.py lab01_out

The driver takes about 15 seconds. It checks all fourteen results against pinned values, that each recurrence ends where the solver's answer is, and the sign rule's loop. If it fails, update this document before teaching.

**Students** need only the handouts: `optimizers.sel`, the fourteen `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** students open `sellab` inside this lab directory:

```text
sel> :load handouts/optimizers.sel
sel> fit
sel> fit via rule(gd) steps 500 start p: p0
sel> fit
sel> xs[500]
```

Any of the recurrences can be indexed to see where a rule stood at a given step, and the figure recipes in [`figures.txt`](figures.txt) can be pasted a line at a time.

[`handouts/optimizers_runs.npz`](handouts/optimizers_runs.npz) holds what the second figure draws: `budget`, the objective and gradient norm where each rule stood at each budget (`lo_gd`, `grad_gd` and so on), and the last 40 points of the sign rule's path (`loop`, `loop_lo`).

---

## 5. The 90 minutes

### 0 to 10: read the source

Walk through `optimizers.sel`. Students identify:

- the valley, its gradient, and the question;
- the three rules, and what each remembers from one step to the next;
- the line that says how many steps.

Ask what is missing from that line that `lbfgs` in lab 00 had without being told. (A reason to stop other than the count.)

### 10 to 20: three answers

Hand out, or run, the three 500-step answers. Put them side by side:

| Rule | Stood at | `lo` | Gradient |
|---|---|---:|---:|
| plain descent | `(-0.436, 0.197)` | 2.1 | 2.2 |
| momentum | `(1.000, 1.000)` | 7.4e-10 | 1.2e-3 |
| sign | `(0.740, 0.560)` | 8.3e-2 | 4.9 |

All three say `ran 500 steps`. Ask which of them is finished, and how anyone could tell from the answer alone. Steer the class to the one number that bears on it: the gradient.

### 20 to 35: the paths

Show [`handouts/three_paths.png`](handouts/three_paths.png):

<img src="handouts/three_paths.png" width="760" alt="Left: the curved valley as a colour map with contour lines, and three paths from the same start. Plain descent zigzags across the valley wall near the start and has barely moved along the floor. The sign rule runs along the floor and stops short of the minimum. Momentum swings wide, overshoots, and ends at the minimum. Right: the objective along each path on a log scale: plain descent nearly flat near 2, the sign rule falling to about 0.1 and then rattling in a band, momentum falling in a ragged line to below 1e-9">

Read the left panel first: where each path is at its end. Then the right: the objective along each path.

Three things to draw out:

- **Plain descent is on the valley floor and crawling.** Its curve is nearly flat, and still falling.
- **Momentum's curve is ragged.** Its objective rose on 242 of its 500 steps. At step 50 it stood at 0.19 and at step 100 at 0.86. A rule can be getting somewhere while getting worse.
- **The sign rule's curve stops falling near step 370 and becomes a band.** It is not noise: the program has none.

### 35 to 50: predict

Before any larger budget is shown, students write down:

> Plain descent stands at `lo = 2.1`. The sign rule stands at `lo = 0.083`, twenty-five times lower. Each is given four times the steps. Which is ahead afterwards?

Most choose the sign rule: it is far ahead and was moving fastest. Measured at 2000 steps: plain descent `3.1e-2`, the sign rule `8.3e-2`, unchanged to every printed figure.

Ask what in the 500-step answers could have warned them. The gradient where the sign rule stood was 4.9, larger than plain descent's 2.2, at a point twenty-five times lower.

### 50 to 65: more steps

Show [`handouts/more_steps.png`](handouts/more_steps.png):

<img src="handouts/more_steps.png" width="760" alt="Left: the gradient norm where each rule stood against the steps it was allowed, both on log scales. Plain descent falls from 2 to 2e-9 across four budgets; momentum falls from 1e-3 to 2e-13 and stays; the sign rule is a flat line near 5. Right: a close view of the valley floor with the sign rule's last 40 steps: four points in a short row across the floor near (0.75, 0.55), well short of the minimum at (1, 1)">

Left: the gradient where each rule stood, against its budget. Plain descent gets there, given sixty-four times the steps. Momentum was there early. The sign rule's line is flat.

Right: the sign rule's last 40 steps. Four points, in a row across the valley floor. Have students work out why from the rule: every step moves each coordinate by exactly 0.01, whatever the size of the gradient, so the rule cannot take a step smaller than the valley is wide. It goes back and forth for ever.

Then the catch in the table. The sign rule's four rows are identical because 500, 2000, 8000 and 32000 are each two more than a multiple of six, and the loop is six steps long. Hand out the 505-step answer: `lo = 0.21`, gradient 14. Five more steps made the answer two and a half times worse.

A sentence for students:

> A budget tells you how long the method worked. Whether it finished is a separate measurement.

### 65 to 80: a method that knows when to stop

Change the last line to `fit via lbfgs start p: p0`:

```text
argmin fit: objective 7.00301e-22 via lbfgs
  converged in 43 iterations, gradient norm 9.93e-10
  p = [1, 1]
  note: a strict local minimum: the Hessian at the solution is positive definite; global optimality is still not checked
```

Forty-three iterations, and a claim. Compare with momentum at 2000 steps: the same point, a smaller gradient (`2.0e-13`), and no claim at all.

Ask why sel does not say `converged` for momentum, when its gradient is smaller. The rule was handed over as a line of arithmetic and a count; sel ran it and reported what it measured. `lbfgs` stops on a test and then checks the curvature, and the word reports that test. Then ask the lab 00 question again: what does the word still not say?

### 80 to 90: exit ticket

Students answer on paper:

1. An answer reads `ran 500 steps, gradient norm 4.87e+00`. Give two different situations it could be describing.
2. What one further run would tell them apart?
3. Momentum's objective rose on nearly half its steps. Give a reason not to stop a method the first time its objective rises.

Expected: it may be on its way and short of steps, or it may be going round a loop that no number of steps will leave. Run it longer and compare the gradient: if it falls, the first; if not, the second (and try a budget that is not a multiple of the first, in case of a loop). For the third: momentum reached `7.4e-10` by a path on which the objective rose 242 times.

---

## 6. What students hand back

One page, using the table in section 3.

1. For each of the three rules, say in one sentence what 500 steps bought, and cite the number that shows it.
2. The sign rule's rows at 500, 2000, 8000 and 32000 steps are identical. A colleague concludes that the rule has converged, since nothing changes. Give two measurements from this lab that show otherwise.
3. Plain descent needed 32000 steps to bring the gradient to `1.9e-9`; `lbfgs` needed 43 iterations for `9.9e-10`. Suggest what a step of the sign rule would have to do differently for it to arrive at all.
4. You are given an answer that says `ran 10000 steps` for a problem with two thousand unknowns, and no picture. List what you would ask for.

**Grading.** For question 2: the gradient there is 4.9, and 505 steps give a different point with `lo = 0.21`. For question 3: take smaller steps as it nears the floor, in any form. For question 4, look for the gradient norm, a run at a different budget, and the objective along the path. A student who reads "nothing changes" as "finished" has missed the lab; a student who asks for the gradient has not.

---

## 7. Instructor notes

- **The four identical rows are a trap, and it caught me.** I first read them as the rule standing still. It is moving on every step. Budgets that share a remainder modulo the loop's length will always agree with each other.
- **The loop was measured, not derived.** The driver checks that the last hundred points of the sign rule's path take exactly those four values and that the last twelve are two turns of one loop. I did not prove that the path stays in it for ever; the solver's answers at 2000, 8000 and 32000 steps are consistent with it and nothing more.
- **"Plain descent arrives" means on these budgets.** At 32000 steps its gradient is `1.9e-9`. No test was applied, and sel still reports `ran 32000 steps`.
- **Momentum's count of 242 rising steps** comes from the recurrence `xm`, evaluated in an exploratory run on the same sel; the driver does not pin it. The values at steps 50 and 100 are from the same run.
- **The note about noise** is what sel attaches to any method that runs a fixed number of steps. This program has no noise. The point for the class is the first line: `ran 500 steps`.
- **sel's main branch says more in the `lbfgs` note.** At `b264961` the note continues: "the objective is a sum of squares, zero only where every squared term vanishes: it is 7e-22, a residual 5e-12 of its size at the start -- they all do". The handout was written by the working checkout and lacks that clause. The other thirteen files are identical on both. If your students' sel prints the longer note, it is a gift: here sel does say something about the whole landscape, and it is worth asking how it could.
- **`rule` cannot be chained.** `fit via rule(mom) >> newton` is refused ("'rule' cannot be chained with >>"). To finish a hand-written rule with a certifying method, students must start the second method from where the first stood.
- **The contour pictures use `log(lo + 0.001)`** so that the valley floor is visible; the objective itself spans six orders of magnitude over the frame.

---

## 8. Checklist

- [ ] The driver runs and prints `all 14 results match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `optimizers.sel`, the fourteen `*.witness.txt` files, and the figures in `handouts/`.
- [ ] No answer at more than 500 steps is shown before the prediction at minute 35.
- [ ] The 505-step answer is held back until the class has explained the four identical rows.

---

## 9. The driver

[`lab01_optimizers.py`](lab01_optimizers.py). It needs only sel (which comes with sellab) and numpy. It writes the source, one file per solve holding what sel printed, and `optimizers_runs.npz` into the folder it is given, along with a `summary.md` holding the table of section 3.
