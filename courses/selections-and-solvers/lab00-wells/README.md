# Selections and solvers, lab 00: thirteen answers to one question

## What "converged" says, and what the picture adds

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students who will use an optimiser in their own work: numerical methods, physics, statistics, machine learning, control.
**Prerequisites:** students can read a gradient and know what a minimum is. No prior SEL.
**Tested against:** sel at commit `49f054a` (a working checkout) and at `b264961` (its main branch), with the same results on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

A solver that reports "converged" has told you that it stopped at a minimum. It has not told you that no lower one exists, and it cannot: from where it stands, every direction goes up. Which minimum it stopped at depends on where it started and on how it moves. The landscape, drawn, shows what the solver could not see.

Students see this with **one program** solved thirteen times. Between solves only the last line changes: the starting point, or the method.

### What an answer can say about itself

| What happened | What sel prints | Where students see it |
|---|---|---|
| Stopped at a minimum | `converged`, and a note: a strict local minimum, with "global optimality is still not checked" | eleven of the thirteen solves, at four different places |
| Stopped where the gradient vanishes but the ground curves down in some direction | `NOT converged`, and a note naming it a saddle point | `newton` from `(-3, -2.7)` |
| Ran a fixed number of steps | `ran 400 steps`, with no claim either way | `adam` from `(1, 0.8)` |

Every one of the eleven is a true statement. Four of them are about the lowest point of the landscape.

### Teaching objective in one sentence

Students should leave able to read what an answer claims and what it does not, to say why two honest runs of one program can disagree, and to check an answer against a picture before believing it is the best one.

---

## 2. The source

Included in [`handouts/wells.sel`](handouts/wells.sel) (the driver also writes it for you).

```math
\begin{aligned}
\mathrm{well}&=\arg\min_{x,\,y\,\in\,\mathbb R}\ V(x,y) \\
V(x,y)&=0.08\,(x^2+y^2)+0.45\sin(2.1x)\cos(2.1y)+0.55\cos\!\big(1.7\sqrt{x^2+y^2+0.2}\big) \\
&\quad-1.6\,e^{-((x-1.2)^2+(y-0.9)^2)}-1.4\,e^{-((x+1.3)^2+(y-1)^2)}-1.3\,e^{-((x-0.2)^2+(y+1.4)^2)}
\end{aligned}
```

```sel
V(x, y) = 0.08 * (x^2 + y^2)
        + 0.45 * sin(2.1 * x) * cos(2.1 * y)
        - 1.6 * exp(-((x - 1.2)^2 + (y - 0.9)^2))
        - 1.4 * exp(-((x + 1.3)^2 + (y - 1.0)^2))
        - 1.3 * exp(-((x - 0.2)^2 + (y + 1.4)^2))
        + 0.55 * cos(1.7 * sqrt(x^2 + y^2 + 0.2))

well = @[x: R, y: R] V(x, y)
well via lbfgs >> newton start x: 1.0, y: 0.8
```

```math
\begin{aligned}
V(x,y)={}&0.08\,(x^2+y^2)+0.45\,\sin(2.1x)\cos(2.1y)
-1.6\,e^{-((x-1.2)^2+(y-0.9)^2)}-1.4\,e^{-((x+1.3)^2+(y-1.0)^2)}\\
&-1.3\,e^{-((x-0.2)^2+(y+1.4)^2)}+0.55\,\cos\!\big(1.7\sqrt{x^2+y^2+0.2}\big)\\[4pt]
\text{well}={}&\arg\min_{(x,y)\in\mathbb{R}^2}\ V(x,y)
\end{aligned}
```

Things to know before class:

- **The program has three parts.** `V` is a landscape: a shallow bowl, a ripple, and three dips of different depths. `well = @[x: R, y: R] V(x, y)` asks for the point where `V` is least. The last line says how to look for it and where to begin.
- **The first two parts are the question. The last line is not part of it.** Changing the method or the start does not change what is being asked for. This lab changes nothing else.
- **`lbfgs >> newton`** runs one method and then hands its answer to a second, which finishes the job and checks the curvature.
- **The three dips are at different depths on purpose:** `1.6`, `1.4` and `1.3`. Nothing in the program says which is deepest once the bowl and the ripple are added.

---

## 3. Measured results

Produced by the driver in section 9.

### Thirteen solves

| Start | Method | Stopped at | V there | Says | Used |
|---|---|---|---:|---|---|
| `(1, 0.8)` | `lbfgs >> newton` | `(1.082, 1.100)` | -2.0673 | converged, a strict local minimum | in class |
| `(-1, 1)` | `lbfgs >> newton` | `(-1.387, 0.912)` | -1.6632 | converged, a strict local minimum | in class |
| `(0, -1)` | `lbfgs >> newton` | `(0.446, -1.465)` | -1.8962 | converged, a strict local minimum | in class |
| `(-3, 3)` | `lbfgs >> newton` | `(-3.774, 3.019)` | 1.2077 | converged, a strict local minimum | in class |
| `(0, 0)` | `lbfgs >> newton` | `(-1.387, 0.912)` | -1.6632 | converged, a strict local minimum | in class, predicted first |
| `(3, 3)` | `lbfgs >> newton` | `(1.082, 1.100)` | -2.0673 | converged, a strict local minimum | in class |
| `(3, 3)` | `newton` | `(-1.387, 0.912)` | -1.6632 | converged, a strict local minimum | in class |
| `(-3, -2.7)` | `newton` | `(-3.084, -2.363)` | 1.6999 | NOT converged: a saddle point | in class |
| `(1, 0.8)` | `adam(0.05, 400)` | `(1.082, 1.100)` | -2.0673 | ran 400 steps | in class |
| `(-0.2, 1)` | `lbfgs >> newton` | `(1.082, 1.100)` | -2.0673 | converged, a strict local minimum | exit ticket |
| `(-0.2, 1)` | `newton` | `(-1.387, 0.912)` | -1.6632 | converged, a strict local minimum | hand-back |
| `(0.6, -0.2)` | `lbfgs >> newton` | `(0.446, -1.465)` | -1.8962 | converged, a strict local minimum | hand-back |
| `(0.6, -0.2)` | `newton` | `(1.082, 1.100)` | -2.0673 | converged, a strict local minimum | hand-back |

### Every start of a grid

The same program solved from each point of a 21 by 21 grid over `[-3, 3]` in both coordinates, 441 starts, with each of two methods.

| Stopped at | V there | Starts, `lbfgs >> newton` | Starts, `newton` |
|---|---:|---:|---:|
| `(1.082, 1.100)`, the deepest | -2.0673 | 157 | 156 |
| `(0.446, -1.465)` | -1.8962 | 129 | 106 |
| `(-1.387, 0.912)` | -1.6632 | 149 | 156 |
| `(-3.774, 3.019)` | 1.2077 | 3 | 1 |
| `(-3.774, -3.019)` | 1.2077 | 3 | 2 |
| `(0.764, 4.581)` | 1.2416 | 0 | 1 |
| `(-5.035, 1.436)` | 1.3009 | 0 | 3 |
| `(-5.035, -1.436)` | 1.3009 | 0 | 1 |
| a saddle point, reported as not converged |  | 0 | 15 |

With `lbfgs >> newton`, 157 of the 441 starts, a little over a third, reach the lowest point. Every one of the other 284 is reported as converged, correctly.

What sel prints for the program as given ([`handouts/well_00_lbfgs_newton.witness.txt`](handouts/well_00_lbfgs_newton.witness.txt)):

```text
well via lbfgs >> newton start x: 1.0, y: 0.8

argmin well: objective -2.06734 via lbfgs >> newton
  converged in 1 iterations, gradient norm 1.79e-11
  x = 1.08214
  y = 1.09993
  note: a strict local minimum: the Hessian at the solution is positive definite; global optimality is still not checked
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab00_wells.py lab00_out

The driver takes about four minutes, nearly all of it the two grids. It checks every solve and both grids against pinned values and fails if any has changed. If it fails, update this document before teaching.

**Students** need only the handouts: `wells.sel`, the thirteen `*.witness.txt` files, and the figures in [`handouts/`](handouts/). Hand out answers and reveal figures one at a time, after the prediction has been made.

**Laptop variant (`sellab`):** this lab is better done live. Students open `sellab` inside this lab directory, load the program, and retype its last line with a start of their own:

```text
sel> :load handouts/wells.sel
sel> well
sel> well via lbfgs >> newton start x: -1.0, y: 1.0
sel> well
sel> :landscape well ; -3..3, -3..3
```

`:landscape` draws the objective around the answer and says whether anything in the window is lower. After the solve above it prints `a lower point is in view: -2.06661 at 1.1, 1.1, against -1.66315`. After the program as given it prints `nothing lower than the answer in this window`.

[`handouts/wells_runs.npz`](handouts/wells_runs.npz) holds what the figures draw: each solve's start and answer (`seg0` to `seg12`, in the order of the table), every answer found (`answers`, `spots`), and for each method the grid starts sorted by where they led (`to0_`, `to1_`, `to2_`, `far_`, `saddle_`, followed by `lbfgs_newton` or `newton`).

---

## 5. The 90 minutes

### 0 to 10: read the source

Walk through `wells.sel`. Students identify:

- the landscape, the question, and the line that says how to look;
- which of those three a different solver would change.

Do not draw the landscape yet.

### 10 to 20: the program as given

Run it, or hand out the first answer. `V = -2.0673` at `(1.082, 1.100)`, `converged`, gradient `1.8e-11`.

Have a student read the note aloud, all of it:

> a strict local minimum: the Hessian at the solution is positive definite; global optimality is still not checked

Ask what the last clause is doing there. Collect answers and do not settle it.

### 20 to 35: change only the start

Three more solves, each handed out or run after the class has guessed its outcome:

| Start | Stopped at | V there |
|---|---|---:|
| `(-1, 1)` | `(-1.387, 0.912)` | -1.6632 |
| `(0, -1)` | `(0.446, -1.465)` | -1.8962 |
| `(-3, 3)` | `(-3.774, 3.019)` | 1.2077 |

Each says `converged`. Each carries the same note. The last has found a point where `V` is positive, more than three units above the first answer.

Ask:

> Four runs of one program gave four answers, and all four say converged. Which of them is wrong?

None. Stay here until someone can say what each answer is actually claiming: that it is lower than everything near it.

### 35 to 50: the picture

Show [`handouts/five_answers.png`](handouts/five_answers.png):

<img src="handouts/five_answers.png" width="760" alt="Left: the landscape as a colour map with contour lines, three dips near the middle and a ring of shallow ones further out; five line segments run from each start to the point where its solve stopped, ending in three different dips and one outer one, and dots mark all eight minima found in the lab. Right: a cut through the landscape along y = 1, with two valleys, the right one deeper, and a ridge between them">

Each line runs from a start to where that solve stopped. The right-hand panel is a cut through two of the valleys: a solver standing in the left one sees ground rising on both sides.

Before revealing the fifth line, put the contour map up alone and ask where a start at `(0, 0)` will end. The origin sits on the hump between the three dips, and most students choose the deepest. Measured: `(-1.387, 0.912)`, the shallowest of the three.

A sentence for students:

> "Converged" is a statement about the neighbourhood of the answer. The picture is a statement about everything in the frame.

### 50 to 65: change only the method

Keep the start at `(3, 3)` and change `lbfgs >> newton` to `newton`:

| Method | Stopped at | V there |
|---|---|---:|
| `lbfgs >> newton` | `(1.082, 1.100)` | -2.0673 |
| `newton` | `(-1.387, 0.912)` | -1.6632 |

The same question, the same start, two methods, two valleys, both converged.

Then `newton` from `(-3, -2.7)`:

```text
argmin well: objective 1.69992 via newton
  NOT converged in 5 iterations, gradient norm 2.75e-12
  x = -3.08416
  y = -2.36326
  note: the gradient vanishes but this is a saddle point, not a minimum: the Hessian has a negative curvature direction -- try seeds 0..9 or an explicit start (start x: v0 on the strategy line)
```

The gradient is `2.75e-12`, smaller than in the first answer of the lab. Ask why this one is refused the word. A vanishing gradient is what a minimum, a maximum and a saddle have in common; sel looks at the curvature as well, and here the ground falls away in one direction.

Then `adam(0.05, 400)` from `(1, 0.8)`. It arrives at the same point as the first solve, to five figures, and its answer says only `ran 400 steps`. Ask what is being withheld, and why that is the honest report for a method that stops when its step budget runs out.

### 65 to 80: every start at once

Show [`handouts/which_valley.png`](handouts/which_valley.png):

<img src="handouts/which_valley.png" width="760" alt="Two panels of 441 dots on a 21 by 21 grid of starting points, coloured by where the solve stopped. Left, lbfgs then newton: three broad regions, one for each central valley, with ragged borders, stray starts inside them, and a few corner starts that led to minima further out. Right, newton alone: the same three regions more broken up, with starts scattered among them that led elsewhere, including fifteen that stopped at a saddle">

Read the left panel first. Each dot is a start, coloured by the answer it led to. 157 of the 441 led to the deepest valley. The regions are roughly the valleys' catchments, but their borders are ragged, and starts in the corners can end in a minimum outside the picture.

Then the right panel: the same starts with `newton` alone. The counts barely move (156, 106, 156), but the regions are broken up, eight starts end at minima further out, and fifteen stop at a saddle and say so.

Ask what a single run from a single start tells you about this program. Then ask what ten runs from ten starts would.

Close with `:landscape`, on a laptop or from [`handouts/landscape_check.png`](handouts/landscape_check.png). After the solve from `(-1, 1)`, sellab says:

    a lower point is in view: -2.06661 at 1.1, 1.1, against -1.66315

and after the program as given:

    nothing lower than the answer in this window

Point at the last three words.

### 80 to 90: exit ticket

Students answer on paper, with the contour map in front of them:

1. A solve starts at `(-0.2, 1)` with `lbfgs >> newton`. It reports `converged`. List everything that report tells you.
2. Which valley do you expect it to end in? Give a reason.
3. Name one thing you could do, without changing the question, to gain confidence that an answer is the lowest point.

Then hand out that answer.

Expected: that the gradient vanishes there and the curvature is positive in every direction, so it is lower than everything near it; nothing about anywhere else. The start lies on the ridge between two valleys, so either is a defensible guess; measured, the deepest, `(1.082, 1.100)`. For the third: solve from several starts and compare, or draw the landscape and look.

---

## 6. What students hand back

One page, using three answers: `newton` from `(-0.2, 1)`, and both methods from `(0.6, -0.2)`.

1. For each, say what the answer claims about itself. Quote the line.
2. From `(-0.2, 1)` the two methods end in different valleys, and from `(0.6, -0.2)` they do again, the other way round. Is one method better at finding the deepest valley? Use the grid table.
3. A colleague reports a result from an optimiser with the sentence "the solver converged, so this is the optimum." Rewrite the sentence so that it says only what was shown.
4. This landscape has two unknowns, so it can be drawn. Yours may have two thousand. Say what you would do in place of looking at the picture, and what that would and would not establish.

**Grading.** For question 2, no: over the grid `lbfgs >> newton` reaches the deepest valley from 157 starts and `newton` from 156, and each wins where the other loses. For question 3, something like "the solver stopped at a strict local minimum; other starts were not tried". Grade the reasoning in questions 3 and 4. A student who says a minimum is certified only against its neighbourhood, and that many starts raise confidence without proving anything, has understood the lab. A student who treats `converged` as `correct` has not.

---

## 7. Instructor notes

- **The landscape is small enough to draw, and that is the point of using it first.** Later labs in this course have unknowns that cannot be drawn, and the habit this lab is meant to form is to ask what the picture would show.
- **Which start leads where is a property of the solver as well as the landscape.** The grid counts are pinned for the sel named above. A change to a line search could move a border start from one valley to another and the driver would fail. The eight minima and their depths belong to the landscape and should not move.
- **"The deepest" means the deepest found.** The lowest of the eight minima in this lab is `(1.082, 1.100)`. I did not prove that nothing lower exists anywhere in the plane. The bowl term `0.08 (x^2 + y^2)` grows without limit while the other terms are bounded, so far from the origin `V` is large; the search was a 21 by 21 grid of starts over `[-3, 3]`, and nothing more.
- **The origin was not checked to be a stationary point.** The lab says it "sits on the hump between the three dips", which is how it looks on the contour map. What was measured is where the solve from there ended.
- **`adam`'s note mentions fresh noise every step.** There is no noise in this program; that is the note sel attaches to that method. The point for the class is that it makes no convergence claim.
- **sel's own advice in the saddle note** ("try seeds 0..9 or an explicit start") is the remedy this lab teaches. Let a student find it there.
- **`:landscape` judges a window.** Its `nothing lower ... in this window` is a statement about the window it drew, sampled on a grid. Do not let it become the new `converged`.
- **The figures' right-hand cut is along `y = 1`,** which passes near, not through, the two upper minima (at `y = 1.100` and `y = 0.912`).

---

## 8. Checklist

- [ ] The driver runs and prints `all 13 solves and both grids match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `wells.sel`, the thirteen `*.witness.txt` files, and the figures in `handouts/`.
- [ ] No picture of the landscape is shown before minute 35.
- [ ] The class has guessed where `(0, 0)` ends before the fifth line is revealed.
- [ ] The note's last clause, "global optimality is still not checked", has been read aloud.

---

## 9. The driver

[`lab00_wells.py`](lab00_wells.py). It needs only sel (which comes with sellab) and numpy. It writes the source, one file per solve holding what sel printed, and `wells_runs.npz` into the folder it is given, along with a `summary.md` holding both tables of section 3.
