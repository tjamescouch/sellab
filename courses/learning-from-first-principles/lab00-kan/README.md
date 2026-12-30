# Learning from first principles, lab 00: a model you can read

## Looking inside tells you what was learned, and what was not

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in computer science, statistics, physics or engineering.
**Prerequisites:** [Selections and Solvers, lab 00](../../selections-and-solvers/lab00-wells/README.md). Mean squared error; the idea of a held-out test set.
**Tested against:** sel at commit `b264961` (its main branch) and at `49f054a` (a working checkout), with identical output on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

A trained model is usually judged by one number, its error on data it has not seen. This model can also be opened. It has three adjustable curves, and after training each can be drawn. Drawing them shows what the number cannot: which parts of the answer the model found, that four trainings with the same error hold four different-looking sets of curves, that one "converged" training learned nothing at all, and where the model's inputs stop being ones it has any basis for.

Students see this with **one program**: a network of three curves, its data, and its loss, trained seven ways.

### Seven trainings

| Run | Training loss | Error on unseen points | Same points, 1.5 times further out | Edge of x matches sin(pi x) | What sel says |
|---|---:|---:|---:|---:|---|
| as written | 1.6e-06 | 2.2e-06 | 1.2 | 1.000 | converged |
| start 2 | 1.6e-06 | 2.2e-06 | 1.9 | 1.000 | converged |
| start 3 | 1.6e-06 | 2.1e-06 | 1.2 | 1.000 | converged |
| start 4 | 1.6e-06 | 2.2e-06 | 1.9 | 1.000 | converged |
| start at zero | 1.9 | 2.2 | 23 | 0.000 | converged |
| 5 terms | 0.0017 | 0.0016 | 3.1 | 0.998 | converged |
| 3 terms | 0.082 | 0.075 | 12 | 0.560 | converged |

Seven "converged". The targets have a variance of 1.895; the start at zero has a loss of 1.9.

### Teaching objective in one sentence

Students should leave able to read a small model's learned functions, to say what is and is not determined by the data, to recognise a model that predicts the average, and to find the edge of the region a model was trained on.

---

## 2. The source

Included in [`handouts/kan.sel`](handouts/kan.sel). It is `kan.sel` from sel's gallery, without the lines that draw its picture.

```math
\begin{aligned}
\mathrm{kan}&=\arg\min_{A\in\mathbb R^{1\times2\times K},\ B\in\mathbb R^{1\times1\times K}}\ \mathrm{mean}_r\big(\mathrm{net}(A,B,X)_r-y_r\big)^2+10^{-9}\Big(\sum A^2+\sum B^2\Big) \\
\mathrm{net}(A,B,x)&=\mathrm{layer}\big(B,\,\mathrm{layer}(A,x)\big)_{:,0},\qquad \mathrm{layer}(C,x)_{bo}=\sum_{i,m}C_{oim}\,\mathrm{cheb}\big(m,\,\tanh x_{bi}\big) \\
\mathrm{cheb}(m,s)&=\cos\big(m\,\mathrm{acos1}(s)\big)
\end{aligned}
```

```sel
cheb(m, s) = cos(m * acos1(s))
acos1(s) = atan2(sqrt(max(1 - s^2, 1e-12)), s)
layer(C, x)[b, o] = C[o, i, m] * T[b, i, m]
  where T[b: 0..len(x)-1, i: 0..len(C[0])-1, m: 0..len(C[0,0])-1] = cheb(m, tanh(x[b, i]))

K = 9
X[r: 0..599, i: 0..1] = 2 * frac(sin(12.9898 * r + 78.233 * i + 1) * 43758.5453) - 1
frac(s) = s - floor(s)
y[r: 0..599] = exp(sin(pi * X[r, 0]) + X[r, 1]^2)
net(A, B, x) = layer(B, layer(A, x))[:, 0]
A0[o: 0..0, i: 0..1, m: 0..K-1] = 0.3 * cos(2 * m + 3 * i + 1) / (1 + m)
B0[o: 0..0, i: 0..0, m: 0..K-1] = 0.3 * cos(3 * m + 1) / (1 + m)
kan = @[A: [1, 2, K], B: [1, 1, K]] mean((net(A, B, X) - y)^2) + 1e-9 * (sum(A^2) + sum(B^2))
kan via lbfgs(8000) start A: A0, B: B0
```

```math
\text{kan}=\arg\min_{A,B}\ \frac{1}{600}\sum_r\big(\mathrm{net}(A,B,X_r)-y_r\big)^2+10^{-9}\big(\lVert A\rVert^2+\lVert B\rVert^2\big),\qquad \mathrm{net}(x_1,x_2)=\phi_B\big(\phi_{A,1}(x_1)+\phi_{A,2}(x_2)\big),\quad \phi_C(s)=\sum_{m}C_m\,T_m(\tanh s)
```

Things to know before class:

- **The data:** 600 points `X` in the square from -1 to 1, made by a fixed formula so that every run sees the same ones. The target is `y = exp(sin(pi x1) + x2^2)`.
- **An edge is a curve.** `layer` evaluates, for each input, a sum of `K = 9` Chebyshev polynomials of `tanh` of that input, with learnable coefficients. That is one adjustable curve per edge.
- **The network has three edges.** One reads `x1`, one reads `x2`; their outputs are added; a third reads the sum. `A` holds the coefficients of the first two, `B` of the third. 27 numbers in all.
- **The objective** is the mean squared error over the 600 points, plus a very small penalty on the size of the coefficients.
- **`A0` and `B0` are the starting coefficients.**
- **The target was built the same way:** a function of `x1` plus a function of `x2`, passed through a third. So this network can represent it exactly, if each edge finds its part.

---

## 3. Measured results

Produced by the driver in section 9. Everything after training is computed in numpy from the learned coefficients by the driver's own forward pass, which is checked against sel's objective.

"Unseen points" are 400 points from the same formula that the training never used. "1.5 times further out" is the same 400 points with both coordinates multiplied by 1.5. "Matches" is the R squared of the best shift-and-scale of the formula's part onto the learned edge.

| Run | Training loss | Error on unseen points, inside | Same points, 1.5 times further out | Edge of x matches sin(pi x) | Edge of y matches y^2 | Says |
|---|---:|---:|---:|---:|---:|---|
| as written | 1.6e-06 | 2.2e-06 | 1.2 | 1.000 | 1.000 | converged |
| start 2 | 1.6e-06 | 2.2e-06 | 1.9 | 1.000 | 1.000 | converged |
| start 3 | 1.6e-06 | 2.1e-06 | 1.2 | 1.000 | 1.000 | converged |
| start 4 | 1.6e-06 | 2.2e-06 | 1.9 | 1.000 | 1.000 | converged |
| start at zero | 1.9 | 2.2 | 23 | 0.000 | 0.000 | converged |
| 5 terms | 0.0017 | 0.0016 | 3.1 | 0.998 | 0.999 | converged |
| 3 terms | 0.082 | 0.075 | 12 | 0.560 | 0.980 | converged |

**The scale of the fit.** The edge of x equals a multiple of `sin(pi x)` plus a constant. The multiple, for the four starts: -0.479, -0.530, +0.486, +0.529.

**Pushed outward** (as written): error `5.1e-07` at half the range, `2.2e-06` at the range, 0.0091 at 1.25 times, 1.2 at 1.5 times, 47 at 1.75 times, 520 at twice.

What sel prints as written and from the start at zero ([`handouts/as_written.witness.txt`](handouts/as_written.witness.txt), [`start_at_zero`](handouts/start_at_zero.witness.txt)):

```text
argmin kan: objective 1.71974e-06 via lbfgs(8000)
  converged in 3525 iterations, gradient norm 1.73e-07
  A = array(1, 2, 9)
  B = array(1, 1, 9)
  note: local search; convexity is not checked, so this may be a local optimum; the objective is not smooth (max), so the gradient test of convergence is unreliable -- check the solution directly
```

```text
argmin kan: objective 1.89529 via lbfgs(8000)
  converged in 2 iterations, gradient norm 3.80e-14
  A = array(1, 2, 9)
  B = array(1, 1, 9)
  note: local search; convexity is not checked, so this may be a local optimum; the objective is not smooth (max), so the gradient test of convergence is unreliable -- check the solution directly
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab00_kan.py lab00_out

The driver takes about 20 seconds. It checks all seven runs against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `kan.sel`, the three `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** training takes a few seconds.

```text
sel> :load handouts/kan.sel
sel> kan
```

To try another start or fewer terms, students edit `A0`, `B0` or `K` in a copy of the file. The driver's `RUNS` list shows the exact edits.

[`handouts/kan_runs.npz`](handouts/kan_runs.npz) holds what the figures draw: for each run, the two inner edges over -1 to 1 (`edge_x_<run>`, `edge_y_<run>`), the outer edge over the range of sums it actually receives (`outer_<run>` against `outer_t_<run>`), and the error as the unseen points are scaled from 0.5 to 2 (`by_scale_<run>`). The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: the whole model on one screen

Students read the program. Find the data, the target, the network, the loss. Draw the network: two inputs, two curves, a sum, one more curve.

Run `kan`. Loss `1.7e-06`, converged. On 400 unseen points the error is `2.2e-06`. By the usual standard, done.

Ask what the model has learned. Students will say "the function". Ask how they know more than that it fits.

### 15 to 35: reading it

Show [`handouts/three_edges.png`](handouts/three_edges.png):

<img src="handouts/three_edges.png" width="760" alt="Three curves. The edge that reads x: a sine-like wave over -1 to 1, peaking at 1.33 near x = -0.5 and bottoming at 0.37 near x = 0.5. The edge that reads y: an arch, 1.10 at y = 0 falling to 0.62 at both ends. The edge that reads their sum: a smoothly decaying curve from 7.2 at a sum of 1.0 to 0.37 at a sum of 2.4">

Students name each curve. The first is a sine wave, upside down. The second is a parabola, upside down. The third decays like an exponential.

The target was `exp(sin(pi x) + y^2)`. The model was given 600 numbers and no formula, and its three curves are the formula's three parts. The driver measures it: each inner edge matches its part, up to a shift and a scale, with an R squared of 1.000.

Ask why upside down. The outer edge decays where `exp` grows. Two sign flips cancel: `exp(s)` is the same as a decaying curve applied to `-s`.

A sentence for students:

> The error told you the model fits. The curves tell you why.

### 35 to 50: four starts

Change the starting coefficients. Three more trainings: the same training loss to two figures, the same error on unseen points.

Are they the same model? Show [`handouts/four_starts.png`](handouts/four_starts.png):

<img src="handouts/four_starts.png" width="760" alt="Left: the edge that reads x from four starts. Two are inverted sine waves at different heights, ranging over 0.37 to 1.33 and -0.02 to 1.04. Two are upright sine waves, ranging over -1.33 to -0.35 and -0.94 to 0.12. Right: the outer edge from two of them. One decays from 7.2 to 0.37 over sums from 1.0 to 2.4. The other rises from 0.37 to 7.2 over sums from -2.2 to -0.7">

Two are upside down and two are not. They sit at different heights and have different sizes: the multiple of `sin(pi x)` is -0.479, -0.530, +0.486 and +0.529. The outer edges are mirror images.

Ask:

> Four models with the same predictions and different insides. Which one is right?

All of them. Stretch or shift an inner edge and the outer edge can undo it. The data fix the shape of each curve and not its sign, size or height.

So what may one report? "The first edge is a sine" is supported by every run. "The first edge has amplitude 0.48" is an accident of the start. Before interpreting a number inside a model, ask whether another training would give the same one.

### 50 to 65: a training that learned nothing

Start every coefficient at zero. `converged in 2 iterations, gradient norm 3.80e-14`. Loss 1.9.

Students say what the model does. Give them one number: the variance of the 600 targets is 1.895. A model whose error equals the variance of its targets is predicting their average for every input.

Read it off the curves, the dashed line in [`handouts/fewer_terms.png`](handouts/fewer_terms.png): the edge that reads x is flat at zero. The model ignores its inputs.

Why does it stop there? With both inner edges at zero, the outer edge only ever sees one input, so all it can do is output a constant, and the best constant is the average. And with the outer edge fitted to a constant, there is no signal telling the inner edges which way to move. The gradient is zero to 14 places.

sel's report is `converged`. Its note says the gradient test is unreliable for this objective and to "check the solution directly". The curves are the direct check.

### 65 to 80: fewer terms, and further out

**Fewer terms.** Same figure:

<img src="handouts/fewer_terms.png" width="560" alt="The edge that reads x in four models. With 9 terms, an inverted sine wave between 0.37 and 1.33. With 5 terms, a similar wave between 0.65 and 1.53. With 3 terms, a curve falling from 6.0 at x = -1 to -0.2 near x = 0.5 and rising to 0.3, not a sine wave. With 9 terms from a start at zero, a flat line at zero">

With 5 terms per edge the loss is 0.0017 and the edge is still a sine wave (R squared 0.998). With 3 terms the loss is 0.082 and the edge of x is no longer one: R squared 0.560. The edge of y, a parabola, survives at 0.980. Students explain: three terms can make a parabola and cannot make a full sine wave.

Both are `converged`. The loss says the 3-term model is worse; the curve says what it gave up.

**Further out.** The model was trained on the square from -1 to 1. Show [`handouts/outside.png`](handouts/outside.png):

<img src="handouts/outside.png" width="560" alt="Mean squared error on unseen points, log scale, against how far out they are pushed as a multiple of the training range, from 0.5 to 2. Flat near 1e-6 up to 1.0, then rising steeply: 1e-2 at 1.25, 1 at 1.5, 50 at 1.75, over 100 beyond 1.8. Two starts give nearly the same curve">

Inside the range, `2.2e-06`. At 1.25 times the range, 0.0091. At 1.5 times, 1.2. At twice, 520. Nine orders of magnitude.

Nothing in the training said what the curves should do out there, and the two starts differ: 1.2 and 1.9 at 1.5 times. Ask how a user of the model would know they had left the range. From the model, they would not. From the program, the range is on the line that defines `X`.

### 80 to 90: exit ticket

Students answer on paper:

1. Four trainings give the same error. Name one thing about the first edge they agree on and one they do not.
2. A training reports converged with a loss equal to the variance of the targets. What has the model learned?
3. The model's error at twice the training range is 520. Was the training faulty?

Expected: its shape, a sine wave; its sign, size and height. Nothing: it outputs the average. No: the training asked only about the square from -1 to 1, and the model is right there.

---

## 6. What students hand back

One page, using the tables in sections 1 and 3 and the four figures.

1. From `three_edges.png`, write the formula the model has learned, as far as the curves determine it.
2. For the four starts, say which features of the edges are the same and which differ, and explain why the predictions are nonetheless the same.
3. For the start at zero, give two pieces of evidence that the model learned nothing. Neither may be "the loss is large".
4. Using the numbers in section 3, state the largest multiple of the training range at which you would trust this model to an error of 0.01, and why you cannot do better by training longer.

**Grading.** For question 1: something of the form `h(a sin(pi x) + b y^2 + c)` with `h` exponential-like; a student who writes specific values for `a` and `b` should be asked about question 2. For question 3: the loss equals the target variance; the inner edges are flat (R squared 0.000); the run stopped after 2 iterations. For question 4: a little under 1.25 times, where the error is 0.0091; the training data contain nothing from outside. A student who ranks the four starts by which is "the real one" has missed the lab.

---

## 7. Instructor notes

- **Every run is not certified,** with the note that the objective is "not smooth (max)". The `max` is in the program's `acos1`, which guards a square root. I report `converged` as sel gives it.
- **The driver's forward pass** is its own numpy and is asserted to reproduce sel's objective (the fit plus the small penalty) to `1e-8` on the 600 training points.
- **"Start 2", "3" and "4"** shift the phase inside the cosine that fills `A0` and `B0` by 0.5, 2 and 4. I chose them arbitrarily. That two flip the sign and two do not is what happened, not something I arranged.
- **The start at zero** is a stationary point for the reason given in the session; I checked the loss against the target variance (1.895) and the flatness of the edges, not the argument itself.
- **Why three terms keep the parabola and lose the sine** is my reading of the R squared values, 0.980 and 0.560.
- **Outside the range** the inputs pass through `tanh`, so the curves flatten far out while the target keeps growing. The error figures are for this target; another would differ.
- **sel's gallery says what this example does not show:** on a target built from random `tanh` ridges, a same-size ordinary network wins. The architecture reads well on the problem built like itself.
- **The coefficient sizes grow as the model shrinks:** the largest is 5.8 as written, 37 with 5 terms and 124 with 3. I did not look into it.

---

## 8. Checklist

- [ ] The driver runs and prints `all 7 runs match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `kan.sel`, the three `*.witness.txt` files, and the figures in `handouts/`.
- [ ] Students have said what they think the model learned before `three_edges.png` is shown.

---

## 9. The driver

[`lab00_kan.py`](lab00_kan.py). It needs only sel (which comes with sellab) and numpy, and reads `handouts/kan.sel`. It writes three files holding what sel printed, and `kan_runs.npz`, into the folder it is given, along with a `summary.md` holding the table of section 3.
