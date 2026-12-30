# Circuits and control, lab 02: an optimal plan, and the actuator you did not mention

## Optimal for the problem you wrote down

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in control, robotics or applied mathematics.
**Prerequisites:** [Selections and Solvers, lab 00](../../selections-and-solvers/lab00-wells/README.md). Discrete-time state equations.
**Tested against:** sel at commit `b264961` (its main branch) and at `49f054a` (a working checkout), with identical output on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

Labs 00 and 01 had landscapes with more than one valley. This one has a single valley with a certified bottom, and the answer still fails, because the landscape was drawn for a machine that does not exist. An optimal plan is optimal for the plant, the cost and the limits written in the program. Leave a limit out and the plan will ask for something the hardware cannot give; what the hardware does instead is not "nearly optimal". Write the limit in and the landscape gains a wall, the answer leans on it, and the cost of the limit turns out to be small.

Students see this with **one program** that plans 40 forces to bring a cart to rest, and a second that differs from it by one line.

### One cart, one actuator that delivers at most 2

| What was applied | Cost | Where the cart ends |
|---|---:|---:|
| the plan as given, on an actuator with no limit | 69.2179 | -0.0000 |
| the plan as given, clipped by the actuator | 234.9268 | 0.9311 |
| a plan solved with the limit written in | 72.5079 | -0.0004 |

The cart starts at 1. The clipped plan leaves it at 0.93 and moving away. The plan that knows about the limit costs 4.8% more than the one that assumed there was none.

### Teaching objective in one sentence

Students should leave able to ask of any optimal answer what it was optimal for, and to put a missing limit into the selection before trusting the plan.

---

## 2. The source

Included in [`handouts/lqr.sel`](handouts/lqr.sel). It is `lqr.sel` from sel's gallery, less its two drawing lines.

```math
\begin{aligned}
\mathrm{lqr}&=\arg\min_{u\in\mathbb R^{H\times1}}\ \sum_{t=0}^{H-1}\big(x_{t+1}\cdot Q\,x_{t+1}+u_t\cdot R\,u_t\big)+x_H\cdot Q_f\,x_H \\
x_t&=A\,x_{t-1}+B\,u_{t-1},\qquad x_0=\mathrm{x0}
\end{aligned}
```

```sel
H  = 40
A  = [[1, 0.1], [0, 1]]
B  = [[0.005], [0.1]]
Q  = [[10, 0], [0, 1]]
R  = [[0.5]]
Qf = [[50, 0], [0, 10]]
x0 = [1.0, 0.0]

lqr = @[u: [H, 1]]
  (+[t] (x[t+1] . (Q x[t+1]) + u[t] . (R u[t]))) + x[H] . (Qf x[H])
  where x[t: 0..H] = A x[t-1] + B u[t-1], x[0] = x0

lqr via newton
```

```math
\text{lqr}=\arg\min_{u}\ \sum_{t=0}^{H-1}\big(x_{t+1}^{\top}Q\,x_{t+1}+u_t^{\top}R\,u_t\big)+x_H^{\top}Q_f\,x_H\qquad\text{where}\quad x_{t+1}=A\,x_t+B\,u_t,\quad x_0\ \text{given}
```

[`handouts/lqr_bounded.sel`](handouts/lqr_bounded.sel) adds `umax = 2.0` and one line to the selection:

```math
\text{s.t.}\quad u\ge-u_{\max},\qquad u\le u_{\max}
```

```sel
  st u >= 0 - umax, u <= umax
```

```math
\text{the same, subject to}\quad -u_{\max}\le u_t\le u_{\max}\ \ \text{for every } t
```

Things to know before class:

- **The plant is a cart:** `x` holds its position and velocity, and `u` is a force. `A` and `B` say how one step of 0.1 changes them.
- **The cart starts at position 1, at rest.** The aim is the origin, at rest.
- **The cost charges** 10 per unit of squared position and 1 per unit of squared velocity at every step, 0.5 per unit of squared force, and a larger charge at the end.
- **The unknown is the whole plan:** 40 forces. The positions are not unknowns; the `where` line computes them from the forces.
- **Nothing in `lqr.sel` limits the force.**

---

## 3. Measured results

Produced by the driver in section 9. Every cost is measured by one numpy simulation of the cart, which the driver checks against sel's objective for each solve.

| What was applied | Cost | Largest force | Final position | Final velocity | Says |
|---|---:|---:|---:|---:|---|
| the plan as given | 69.2179 | 3.79 | -0.0000 | 0.0048 | converged, certified |
| the plan, clipped at 2 | 234.9268 | 2.00 | 0.9311 | 0.2419 | |
| the feedback law, clipped at 2 | 72.5079 | 2.00 | -0.0004 | 0.0057 | |
| a plan solved with the limit 2 written in | 72.5079 | 2.00 | -0.0004 | 0.0057 | converged, certified |
| the plan, clipped at 1 | 783.0644 | 1.00 | 1.9409 | 0.5032 | |
| the feedback law, clipped at 1 | 85.7382 | 1.00 | -0.0018 | 0.0081 | |
| a plan solved with the limit 1 written in | 85.7382 | 1.00 | -0.0018 | 0.0081 | converged, certified |

The plan as given opens with forces of -3.791 and -2.581. With the limit 2 written in, 3 of the 40 forces sit at the limit; with the limit 1, 7 do.

"The feedback law" is the textbook solution of the same problem (the backward Riccati recursion), which gives each force as a multiple of the cart's current position and velocity. With no limit it reproduces the plan as given to `1e-9`. Clipped, and fed the cart's actual state, it applies the same forces as the plan solved with the limit written in: to `4e-12` at limit 2 and `2e-10` at limit 1.

What sel prints for the two plans ([`handouts/plan.witness.txt`](handouts/plan.witness.txt), [`handouts/bounded_2.witness.txt`](handouts/bounded_2.witness.txt)):

```text
argmin lqr: objective 69.2179 via newton
  converged in 2 iterations, gradient norm 4.94e-13
  u = array(40, 1)
  note: a strict local minimum: the Hessian at the solution is positive definite; global optimality is still not checked
```

```text
argmin lqr: objective 72.5079 via newton
  converged in 15 iterations, gradient norm 7.19e-09, constraint violation 3.80e-12
  u = array(40, 1)
  note: local search; convexity is not checked, so this may be a local optimum
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab02_lqr.py lab02_out

The driver takes about 5 seconds. It checks all seven results against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `lqr.sel`, `lqr_bounded.sel`, the three `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):**

```text
sel> :load handouts/lqr.sel
sel> lqr
sel> :load handouts/lqr_bounded.sel
sel> lqr
sel> umax = 1.0
sel> lqr
```

[`handouts/lqr_runs.npz`](handouts/lqr_runs.npz) holds what the figures draw: the cart's position (`pos_...`) and the forces (`force_...`) for each row of the table. The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: the plan

Walk through `lqr.sel`. Students identify the plant, the cost and the unknown. Run `lqr`, or hand out its answer: converged in 2 iterations, certified, "a strict local minimum: the Hessian … is positive definite".

Ask why two iterations. The cost is a quadratic in the 40 forces, so Newton's first step lands on the bottom. One valley; no question of which. Compare with lab 00.

Show the blue curve of [`handouts/where_the_cart_goes.png`](handouts/where_the_cart_goes.png): the cart glides to the origin in about 20 steps.

### 15 to 30: the actuator

Give the first two forces of the plan: -3.791 and -2.581. Then tell the class the motor delivers at most 2.

Ask:

> The plan asks for 3.79 and gets 2. Roughly what happens to the cart?

Collect predictions. Most expect a slower approach and a slightly higher cost.

Show the left panel:

<img src="handouts/where_the_cart_goes.png" width="760" alt="Two panels of cart position against step, both starting at 1. Left, an actuator limited to 2: the plan as given falls smoothly to zero by step 20; the clipped plan falls to 0.40 at step 15, then turns round and climbs back to 0.93 at step 40; the plan solved with the limit falls to zero a little later than the first. Right, an actuator limited to 1: the clipped plan dips to 0.72 near step 12 and then climbs steadily to 1.94; the plan solved with the limit reaches zero near step 25">

The clipped cart slows, stops at 0.40, turns round and goes back. It ends at 0.93, moving away at 0.24. Cost 234.93 against 69.22.

### 30 to 45: why it fails this way

Show [`handouts/the_forces.png`](handouts/the_forces.png):

<img src="handouts/the_forces.png" width="560" alt="Force against step for the first 25 steps. The plan as given starts at -3.8, rises through zero at step 5, peaks at 0.83 near step 10 and decays. The clipped plan is flat at -2 for two steps and then identical to the plan. The plan solved with the limit is flat at -2 for three steps, rises more slowly, crosses zero near step 6, and joins the others after step 11">

The plan pushes hard for five steps and then brakes. Clipping removed part of the push and none of the braking. Students estimate the missing push from the first two forces: `(1.79 + 0.58) x 0.1 = 0.24` units of velocity. The cart's final velocity is 0.242.

A sentence for students:

> The plan's braking was computed for a cart moving at the speed the full push would have given it.

The plan is a list of forces against time. It does not look at the cart.

### 45 to 60: write the limit in

Students open `lqr_bounded.sel` and find the one line that differs. Run it. Cost 72.51; three forces at the limit; the cart reaches the origin.

Back to `the_forces.png`, green curve. It holds -2 for three steps where the clipped plan held it for two, and it starts braking later and more gently. It has re-planned everything after the limit, which clipping cannot do.

Ask what the limit cost: 72.51 against 69.22, or 4.8%. And what ignoring it cost: 234.93.

Now the landscape. With the limit written in, the valley is the same quadratic and part of it is fenced off. The unconstrained bottom lies outside the fence. The answer is the lowest point inside, and it rests against the fence in three of its forty directions. Read the second report: `constraint violation 3.80e-12`.

Right panel of `where_the_cart_goes.png`, for a limit of 1: the clipped plan ends at 1.94, further away than it started; the bounded plan costs 85.74.

### 60 to 75: a plan and a law

Tell the class there is a third option, which control engineers reach for first: do not store the forces, store a rule that computes each force from where the cart is now. That is the feedback law. Clip its output at 2 and feed it the cart's actual state.

Students predict where it falls between 72.51 and 234.93.

It costs 72.5079: the same as the bounded plan to four places. Its forces are the bounded plan's to `4e-12`.

Ask why feedback survives clipping and the plan does not. After the clipped push, the law sees a cart that is slower than expected and asks for more push. The plan does not see anything.

Be careful with the claim. Here the clipped law is the constrained optimum, to the precision measured, at both limits. That is a fact about this cart and these limits. It is not a theorem that clipping a feedback law is optimal.

### 75 to 90: exit ticket

Students answer on paper:

1. A solver certifies a plan as a strict minimum. List two things the certificate does not cover.
2. Why did clipping the plan do more harm than a 4.8% increase in cost?
3. Name a limit in a system you work with that an optimiser would need to be told about.

Expected: whether the plant, cost and limits in the program match the real machine; anything not written in. Because the rest of the plan assumed the full force had been applied. The third is the student's own.

---

## 6. What students hand back

One page, using the table in section 3 and both figures.

1. State what `lqr.sel`'s certified answer is optimal for, in one sentence that names the plant, the cost and the limits.
2. From the first two forces, estimate the clipped cart's final velocity at limit 2 and compare with the table.
3. Compare the three limit-2 rows. Rank them and explain the ranking.
4. A colleague says "the optimiser found forces above the motor's rating, so the optimiser is wrong". Rewrite the sentence.

**Grading.** For question 2: 0.24 against 0.2419. For question 3: the bounded plan and the clipped feedback law tie at 72.5079; the clipped plan is 234.9268. For question 4, something like "the optimiser was not told the motor's rating; with the rating written in as a constraint it finds a plan that respects it at 4.8% higher cost". A student who blames the solver has missed the lab.

---

## 7. Instructor notes

- **The clipped feedback law matching the bounded plan** was measured at two limits on one cart from one start. I did not vary the start, the cost or the plant. Do not teach it as general.
- **"Feedback law" here is time-varying:** one pair of gains per step, from the backward recursion. The driver computes it in numpy and asserts that, unclipped, it reproduces sel's plan to `1e-9`.
- **The bounded solve's note is weaker than the unbounded one's.** With no limit sel reports a positive-definite Hessian; with the limit it says only "local search; convexity is not checked". Both problems are convex by their form, which makes any minimum the global one; sel did not check that, and neither did I beyond the agreement with the feedback law.
- **The estimate of the missing push, 0.24,** treats each step of force as adding `0.1 x force` to the velocity, which is what `B` says.
- **The cost reads the state after each step,** `x[t+1]`, as the gallery example does. The driver's simulation follows the same convention.
- **No noise, no model error.** The only mismatch between the plan and the machine in this lab is the force limit. A plan also fails when the plant differs from the model; I did not measure that here.

---

## 8. Checklist

- [ ] The driver runs and prints `all 7 results match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `lqr.sel`, `lqr_bounded.sel`, the three `*.witness.txt` files, and the figures in `handouts/`.
- [ ] Students have predicted the clipped cart's path before the figure is shown.
- [ ] Students have predicted the clipped feedback law's cost before it is given.

---

## 9. The driver

[`lab02_lqr.py`](lab02_lqr.py). It needs only sel (which comes with sellab) and numpy, and reads the two programs in `handouts/`. It writes the programs, one file per solve holding what sel printed, and `lqr_runs.npz` into the folder it is given, along with a `summary.md` holding the table of section 3.
