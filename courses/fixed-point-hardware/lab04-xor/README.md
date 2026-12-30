# SEL lab 04: seventy-six out of seventy-six

## A right decision, a wrong margin, and a test set that could not tell

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in numerical methods, DSP, control, or hardware for ML.
**Prerequisites:** [Lab 01](../lab01-fir8/README.md) (constants rounded to the word) and [Lab 02](../lab02-pendulum/README.md) (a pass is a statement about one stream). Students know what a classifier's logits are. No Verilog.
**Tested against:** sel2rtl `2b8e020` (package version 0.5.3), run from a checkout; sel at commit `49f054a`, from a working checkout, for the training; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24. The simulators (Icarus, owaveform) and sel2rtl's proofs for this network were not run.

---

## 1. The claim

A classifier in fixed point can give the right class at every test point while its logits are well off, because a class changes only when the error is larger than the margin, and a test set drawn away from the decision boundary has large margins everywhere. Run the same chip on inputs near the boundary and it gives the other class.

Students see this with **one network** built sixteen times. Between builds the word format changes, and so does the stream of inputs it is run on: the 76 points it was trained on, or a grid over the whole input square.

### What the build can say

| What happened | What the build says | Where students see it |
|---|---|---|
| Logits close enough, every class the same as the float run's | Built | every word from `Q6.12` to `Q6.4`, on the training points |
| A logit too far from the float run | Refused, naming `y__0` or `y__1` and the drift | `Q6.3` on the training points; `Q6.4` on the grid |
| A point given the other class | Refused, naming `y__2`, with a drift of 1 | `Q6.10`, `Q6.8` and `Q6.6` on the grid |

The first and third rows are the same words. Only the stream differs.

### Teaching objective in one sentence

Students should leave able to say what a test set can and cannot detect about a fixed-point classifier, and to count, from the float run alone, the inputs at which a given error could change the class.

---

## 2. The source

Included in [`handouts/xor.sel`](handouts/xor.sel) (the driver also writes it for you).

```math
\mathrm{xor}(x)=\big(y_0,\ y_1,\ \mathrm{top}(y)\big),\qquad y=W_2\,\mathrm{relu}(W_1x+b_1)+b_2,\qquad \mathrm{top}(y)=\arg\max_i\ y_i
```

```sel
xor(x) = [y[0], y[1], top(y)]
  where y = W2 relu(W1 x + b1) + b2
```

```math
y=W_2\,\mathrm{relu}(W_1x+b_1)+b_2,\qquad x\in[-1,1]^2,\quad W_1\in\mathbb{R}^{4\times 2},\quad W_2\in\mathbb{R}^{2\times 4},
\qquad \text{class}=\arg\max_k\,y_k
```

Things to know before class:

- **A network with two inputs, four hidden units and two logits.** It outputs both logits and the class they pick: `y__0`, `y__1` and `y__2` in the reports.
- **The weights are constants of the build.** The driver trains them in sel, in floating point, on 76 points and writes them to [`handouts/xor_weights.npz`](handouts/xor_weights.npz). The float network classifies all 76 correctly.
- **The task is XOR-like:** a point is class 1 when its two coordinates have opposite signs. So the decision boundary runs along the two axes.
- **No training point is within 0.2 of an axis.** They were drawn uniformly from the square and those near an axis were discarded, which is a common way to make a small problem cleanly separable. It matters for everything that follows.
- **The margin** in this lab is logit 1 minus logit 0. Its sign is the class. In the float run the logits lie between `-9.59` and `9.59`, and the smallest margin over the training points is `3.27` in size.
- **Every word here has six integer bits.** Narrowing the integer part is Lab 02's subject and is not explored in this one.

---

## 3. Measured results

Produced by the driver in section 9. The float check covers both logits and the class, with `max_error = 0.5` unless the row says otherwise. The four columns on the right are not in any report: the driver measures them from the traces.

| Build | Bits | Points | Result | Larger logit error, or refusal | Given the other class | Largest margin error | Points whose float margin is no larger | Smallest margin: chip, float | Used |
|---|---:|---:|---|---|---:|---:|---:|---|---|
| `Q6.12`, training | 18 | 76 | built | 0.0023 | 0 | 0.0045 | 0 | 3.3, 3.3 | in class |
| `Q6.8`, training | 14 | 76 | built | 0.048 | 0 | 0.091 | 0 | 3.3, 3.3 | in class |
| `Q6.6`, training | 12 | 76 | built | 0.13 | 0 | 0.25 | 0 | 3.3, 3.3 | in class |
| `Q6.4`, training | 10 | 76 | built | 0.44 | 0 | 0.87 | 0 | 2.8, 3.3 | in class |
| `Q6.3`, training | 9 | 76 | refused | the fixed-point 'y__0' drifts 1.18 from the float run of the same graph (bound 0.5) |  |  |  |  | in class |
| `Q6.12`, grid | 18 | 1681 | built | 0.0025 | 0 | 0.0047 | 0 | 0.0073, 0.0049 | in class |
| `Q6.8`, grid | 14 | 1681 | refused | the fixed-point 'y__2' drifts 1 from the float run of the same graph (bound 0.5) |  |  |  |  | in class |
| `Q6.6`, grid | 12 | 1681 | refused | the fixed-point 'y__2' drifts 1 from the float run of the same graph (bound 0.5) |  |  |  |  | in class |
| `Q6.4`, grid | 10 | 1681 | refused | the fixed-point 'y__0' drifts 0.547 from the float run of the same graph (bound 0.5) |  |  |  |  | in class |
| `Q6.8`, grid, bound 5 | 14 | 1681 | built | 0.050 | 2 | 0.088 | 12 | 0.0039, 0.0049 | in class |
| `Q6.6`, grid, bound 5 | 12 | 1681 | built | 0.17 | 10 | 0.32 | 47 | 0.016, 0.0049 | in class, predicted first |
| `Q6.4`, grid, bound 5 | 10 | 1681 | built | 0.55 | 24 | 1.1 | 156 | 0, 0.0049 | in class |
| `Q6.5`, grid, bound 5 | 11 | 1681 | built | 0.34 | 12 | 0.64 | 91 | 0.031, 0.0049 | exit ticket |
| `Q6.10`, grid | 16 | 1681 | refused | the fixed-point 'y__2' drifts 1 from the float run of the same graph (bound 0.5) |  |  |  |  | hand-back |
| `Q6.3`, grid, bound 5 | 9 | 1681 | built | 1.2 | 44 | 2.4 | 344 | 0, 0.0049 | hand-back |
| `Q6.2`, grid, bound 5 | 8 | 1681 | built | 2.2 | 85 | 4.2 | 623 | 0, 0.0049 | hand-back |

The builds at a bound of 5 exist so that the chip's outputs can be inspected. With the class counted in the check, any bound under 1 refuses a build the moment one point changes class, and a refused build writes no outputs. A bound of 5 is not a bound anyone should ship with.

A report, as students receive it ([`handouts/xor_q6_4_training.report.txt`](handouts/xor_q6_4_training.report.txt)):

```text
build: xor_q6_4_training
format: Q6.4 (10 bits, 4 fraction bits)
float check: both logits and the class, max_error 0.5
stream: 76 points, the training set

result: built
max_error_vs_float: logit 0 0.43722, logit 1 0.437225, class 0
constants that round to zero: -0.0178

notes:
note: xor_q6_4_training: [-0.01779012790905502] round(s) to zero in Q6.4; the float checks judge the result
```

---

## 4. Setup

**Instructor machine**

    git clone https://github.com/tjamescouch/sel2rtl && cd sel2rtl
    pip install -e .
    python3 /path/to/lab04_xor.py lab04_out

The driver needs sel as well as sel2rtl, because it trains the network. It takes under twenty seconds. It checks every result against pinned values, and checks its own floating-point network against the compiler's on every passing build; it fails if either has changed. If it fails, update this document before teaching.

**Students** need only the handouts: `xor.sel`, the sixteen `*.report.txt` files, and the figures in [`handouts/`](handouts/). Hand out reports and reveal figures one at a time, after the prediction for that build has been made.

**Laptop variant (pure `sellab`):** students can open `sellab` inside this lab directory and replay any block from [`figures.txt`](figures.txt), or ask the float network for the margin anywhere in the square:

```text
sel> :load handouts/xor.sel
sel> W1 = npz("xor_weights.npz", "W1")
sel> b1 = npz("xor_weights.npz", "b1")
sel> W2 = npz("xor_weights.npz", "W2")
sel> b2 = npz("xor_weights.npz", "b2")
sel> margin(a, b) = xor([a, b])[1] - xor([a, b])[0]
sel> margin(0.75, 0.75)
sel> margin(0.05, 0.75)
```

[`handouts/xor_points.npz`](handouts/xor_points.npz) holds the training points `X` with their classes `Y` and the grid `G`. [`handouts/xor_maps.npz`](handouts/xor_maps.npz) holds what the figures draw: the training points by class (`zero`, `one`), the grid points given the other class in `Q6.4` and `Q6.6` (`other4`, `other6`), and the margin at every grid point in the float run and in those two builds (`float`, `chip4`, `chip6`).

---

## 5. The 90 minutes

### 0 to 10: read the source as mathematics

Walk through `xor.sel`. Students identify:

- the three outputs, and that the third is decided by the first two;
- what is a constant of the build (all four arrays of weights);
- where the decision boundary of the task is.

Define the margin, and have a student say why its sign is the class.

### 10 to 25: narrow the word on the test set

The team's test set is the 76 training points. Hand out the builds on it, widest first: `Q6.12`, `Q6.8`, `Q6.6`, `Q6.4`. All four build. In every report the class error is 0: the chip picks the same class as the float network at all 76 points, and the float network was right at all 76.

Then `Q6.3`: refused, a logit has drifted `1.18` against a bound of `0.5`.

Ask the class which word they would ship. The argument for `Q6.4` writes itself: ten bits in place of eighteen, and 76 out of 76. Write it on the board and leave it there.

### 25 to 40: the same words on another stream

Now run the same four words on a 41 by 41 grid of inputs covering the whole square. Hand out the reports in the same order.

`Q6.12` builds. `Q6.8` does not:

    the fixed-point 'y__2' drifts 1 from the float run of the same graph (bound 0.5); refusing the build

Have a student say what `y__2` is, and what a drift of 1 in it means. It is the class, and somewhere on the grid the chip picked the other one.

`Q6.6`: the same refusal. `Q6.4`: refused on a logit this time, `0.547`.

Ask:

> On one stream these three words are right 76 times out of 76. On the other they are refused. Which report is wrong?

Neither. Stay here until someone says that both are true statements about the stream they were given.

### 40 to 55: where

To see where, the builds have to complete, so the bound is loosened to 5 for inspection only. `Q6.4` on the grid then gives the other class at **24** of the 1681 points, and `Q6.6` at 10.

Show [`handouts/where_it_changes.png`](handouts/where_it_changes.png):

<img src="handouts/where_it_changes.png" width="760" alt="Left: the float network's margin over the input square, negative in the upper-right and lower-left quadrants and positive in the other two, with the 76 training points drawn on it, none of them near the axes. Right: the same map with the grid points the chip gives the other class, 24 for Q6.4 and 10 for Q6.6, all lying along the pale band where the margin is near zero">

Read the two panels together:

- on the left, the training points. The band along the axes, where the margin passes through zero, has none;
- on the right, every point whose class changed. All of them are in that band.

The smallest margin at any training point is `3.27`. The largest error `Q6.4` makes in the margin at a training point is `0.87`. No training point was ever at risk, at this word or at several narrower ones.

A sentence for students:

> A test set made of easy cases says nothing about the hard ones, however many of them it gets right.

### 55 to 70: counting the points at risk

A class can change only where the error in the margin is at least as large as the margin. So the float run alone gives a ceiling: count the inputs whose margin is no larger than the error.

Give the class this, and withhold the last column:

| Word, on the grid | Largest margin error | Grid points whose float margin is no larger | Given the other class |
|---|---:|---:|---:|
| `Q6.8` | 0.088 | 12 | 2 |
| `Q6.6` | 0.32 | 47 | ? |
| `Q6.4` | 1.1 | 156 | ? |

Students give a ceiling for each: at most 47, at most 156. Then the measured counts: **10** and **24**.

Ask why the ceiling is loose. The largest error is not made at every point, and where it is made it does not always push the margin toward zero.

Show [`handouts/two_margins.png`](handouts/two_margins.png):

<img src="handouts/two_margins.png" width="760" alt="Left: the margin in the Q6.4 build against the margin in the float run for all 1681 grid points, lying in a band along the line of equal margins from about minus 8 to 19. Right: the same near zero, where the points scatter by up to about one unit around the line and some fall in the two quadrants where the signs differ">

In the right-hand panel the points in the upper-left and lower-right quadrants are the ones whose class changed: the float margin has one sign and the chip's the other. Points sitting on the horizontal line are ones where the chip's two logits came out equal.

### 70 to 80: a right decision with a wrong margin

Go back to the build on the board, `Q6.4` on the training points, and read its report again. Every class is right. And:

- each logit is off by up to `0.44`;
- the smallest margin over the 76 points has fallen from `3.27` to `2.81`;
- one weight, `-0.0178`, is zero in the datapath (Lab 01's dead tap).

Ask where that would matter even with every class right. Anywhere the logits are used as more than a vote: a confidence threshold, a probability, a ranking, an input to another stage.

A sentence for students:

> The class is one bit of what the network computed. A test that looks only at that bit cannot see the rest go wrong.

### 80 to 90: exit ticket

Students answer on paper, with only this in front of them: *`Q6.5` on the grid makes a largest margin error of 0.64, and 91 grid points have a float margin no larger than that.*

1. At most how many grid points can be given the other class?
2. The same word, built on the 76 training points, reports a class error of 0. What does that tell you about the grid?
3. Would it pass on the grid at a bound of 0.5?

Then hand out the `Q6.5` report at a bound of 5.

Expected: at most 91 (measured: 12). Nothing: the training points have margins of at least 3.27 and the error is 0.64. No: the class is in the check, and one changed class is a drift of 1.

---

## 6. What students hand back

One page, using three reports: `Q6.10` on the grid, and `Q6.3` and `Q6.2` on the grid at a bound of 5.

1. Classify each build using the table in section 1. Quote the report line that supports each classification.
2. The `Q6.10` refusal names `y__2` and a drift of 1. Say what values that drift can take, and what the smallest number of grid points is that could have caused this refusal.
3. For `Q6.2`, 623 grid points have a float margin no larger than the largest margin error, and 85 were given the other class. Give two reasons the first number is so much larger than the second.
4. A colleague says: "At ten bits it gets 100% on the test set, so ten bits is enough." Write two sentences in reply, using the word *margin*.

**Grading.** For question 2: 0 or 1 at each point, so the drift is 1 whenever any point changed; one point is enough. Grade the reasoning in questions 3 and 4. A student who says the test set's margins were all far larger than the error, so the test could not have failed, has understood the lab. A student who treats the accuracy figure as a property of the chip, and not of the chip on those inputs, has not.

---

## 7. Instructor notes

- **No word is safe everywhere.** `Q6.12` passes on this grid with a largest margin error of `0.0047`, and the smallest float margin on the grid is `0.0049`. That is a near miss: a finer grid has points closer to the boundary, and `Q6.12` would change the class at some of them. The lab's point is where the changes are and how many, not that some word has none.
- **The "points at risk" count is a ceiling, and the driver asserts it as one:** every point given the other class has a float margin no larger than the margin error at that point. That is arithmetic and holds for any classifier. How loose the ceiling is depends on the network and the stream.
- **The margin error has to come from somewhere.** In class it is read off a completed build. I did not derive it from the word format; Lab 01's "a few LSBs" does not carry over directly, because here errors pass through two layers of weights as large as 3.9.
- **The class is part of the float check,** which is why three refusals name `y__2`. The builds at a bound of 5 are for inspection. Say so, or a student will conclude that loosening the bound is how one gets a build through.
- **The training is done by the driver,** in sel, with `lbfgs` from seed 0, and the weights are pinned only through the results. If a sel change moves the weights, the driver fails. The sel used was a working checkout at `49f054a`, not a release.
- **Only six integer bits were used.** While preparing the lab I tried one word with five, and it changed classes at points with large margins, which looks like Lab 02's lesson again. I did not pursue it and it is not in the driver.
- **The grid contains points on the axes,** where the task itself is undefined (the product of the coordinates is zero). The lab compares the chip with the float network, not with the task, so this does not affect any count.
- **sel2rtl's own example for this network** reports a proof that no input in the square overflows an 18-bit word, and a proof of the Verilog. Neither was run here.
- **Bit-exact is a separate claim.** Checking a build in the simulators was not done for this lab.

---

## 8. Checklist

- [ ] The driver runs and prints `all 16 results match the pinned values, and the driver's float network equals every passing build's`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `xor.sel`, the sixteen `*.report.txt` files, and the figures in `handouts/`.
- [ ] The argument for `Q6.4` is on the board before any grid report is handed out.
- [ ] `where_it_changes.png` is not shown before minute 40.
- [ ] The counts for `Q6.6` and `Q6.4` are not on any slide before students give their ceilings.
- [ ] The bound of 5 has been called what it is.
- [ ] If the simulators or the proofs are mentioned, they have been run on these builds.

---

## 9. The driver

[`lab04_xor.py`](lab04_xor.py). It trains the network, then writes the source, the weights, the points, one report per build, one trace file per passing build and `xor_maps.npz` into the folder it is given, along with the Verilog and JSON the compiler produces and a `summary.md` holding the table of section 3. Only the source, weights, points, reports, traces and `xor_maps.npz` are kept in [`handouts/`](handouts/).
