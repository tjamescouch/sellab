# SEL lab 03: the chip that learns

## What the build compared, and what it did not

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in numerical methods, DSP, control, or hardware for ML.
**Prerequisites:** [Lab 00](../lab00-rosenbrock/README.md) (a register that stalls) and [Lab 01](../lab01-fir8/README.md) (error in LSBs). Students know what gradient descent on a squared error is. No Verilog.
**Tested against:** sel2rtl `2b8e020` (package version 0.5.3), run from a checkout; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24. The simulators (Icarus, owaveform) were not run.

---

## 1. The claim

In Labs 01 and 02 the answer was solved in software and the hardware carried it. Here the hardware is the solver: four registers hold four weights, and every clock takes one step of gradient descent. A build is checked against the same learner in floating point. Whether that learner has learned anything is a different question, and the report does not answer it.

Students see this with **one source program** built thirteen times. Between builds only the word format and the step size change.

### Two distances

| Distance | From | To | Who measures it |
|---|---|---|---|
| The error the build reports | the chip's weights | the float run's weights, same learner, same stream | the compiler, on every build |
| How well it learned | the chip's weights | the weights it was supposed to learn | nobody, unless you ask |

The most precise build in this lab by the first measure is among the worst by the second.

### Teaching objective in one sentence

Students should leave able to say which of the two distances a passing build bounds, to predict the other with a pencil, and to explain why a learner in fixed point stops within about an LSB of its target and no closer.

---

## 2. The source

Included in [`handouts/learn.sel`](handouts/learn.sel) (the driver also writes it for you).

```math
w_t=w_{t-1}-\mathit{lr}\,\big((w_{t-1}\cdot x_{t-1})-\mathit{yt}_{t-1}\big)\,x_{t-1},\qquad w_0=(0,0,0,0),\qquad t=0,\dots,N
```

```sel
N = 600

learn(x, yt, lr) = w
  where w[t: 0..N] = w[t-1] - lr * (((w[t-1] . x[t-1]) - yt[t-1]) * x[t-1])
        w[0] = [0.0, 0.0, 0.0, 0.0]
```

```math
w_t=w_{t-1}-\mathrm{lr}\,\big(w_{t-1}\cdot x_{t-1}-y_{t-1}\big)\,x_{t-1},\qquad w_0=0,\qquad w_t\in\mathbb{R}^4
```

Things to know before class:

- **Nothing is solved.** There is no `@` in this program. `w` is a vector of four numbers carried from clock to clock; the compiler makes it four registers, `w__0` to `w__3`.
- **Each clock is one gradient step** on the squared error of one sample: `w . x` is the prediction, `yt` is what it should have been, and the weights move against the error times the input.
- **The stream** is in [`handouts/lms_data.npz`](handouts/lms_data.npz): `x` is 601 samples of four inputs, each uniform in `[-1, 1]`, and `yt` is `x` weighted by `0.6, -0.3, 0.2, -0.5` for the first 300 samples and by `-0.4, 0.7, -0.2, 0.3` after that. There is no noise. The learner is never told either set.
- **`lr` is the step size.** It is a constant of the build, not a signal: a different `lr` is a different chip.

---

## 3. Measured results

Produced by the driver in section 9. The float check has `max_error = 0.005` on the weights. The four columns on the right are not in any report: the driver measures them from the traces, and for a refused build only the float run's are available. "At the flip" means after 300 clocks, just before the weights being learned change; each entry is the largest of the four weights' distances.

| Build | Bits | Result | Error vs float, or refusal | Chip to the first weights, at the flip | Float run, at the flip | Chip to the second weights, at the end | Float run, at the end | Used |
|---|---:|---|---|---:|---:|---:|---:|---|
| `Q8.16`, step 0.05 | 24 | built | 8.2e-05 | 0.0055 | 0.0056 | 0.0054 | 0.0054 | in class |
| `Q4.10`, step 0.05 | 14 | refused | the fixed-point 'w__1' drifts 0.005 from the float run of the same graph (bound 0.005) |  | 0.0056 |  | 0.0054 | in class |
| `Q4.12`, step 0.05 | 16 | built | 0.0013 | 0.0058 | 0.0056 | 0.0051 | 0.0054 | in class |
| `Q8.16`, step 0.01 | 24 | built | 0.00017 | 0.23 | 0.23 | 0.31 | 0.31 | in class, predicted first |
| `Q8.16`, step 0.2 | 24 | built | 4.3e-05 | 9.2e-06 | 1.0e-08 | 2.1e-05 | 7.4e-09 | in class |
| `Q4.8`, step 0.2 | 12 | refused | the fixed-point 'w__0' drifts 0.00856 from the float run of the same graph (bound 0.005) |  | 1.0e-08 |  | 7.4e-09 | in class |
| `Q4.10`, step 0.2 | 14 | built | 0.0024 | 0.0014 | 1.0e-08 | 0.0012 | 7.4e-09 | in class |
| `Q4.12`, step 0.2 | 16 | built | 0.00058 | 0.00024 | 1.0e-08 | 0.00020 | 7.4e-09 | in class |
| `Q4.14`, step 0.2 | 18 | built | 0.00019 | 4.9e-05 | 1.0e-08 | 7.3e-05 | 7.4e-09 | in class |
| `Q4.12`, step 0.01 | 16 | built | 0.0020 | 0.23 | 0.23 | 0.31 | 0.31 | exit ticket |
| `Q4.10`, step 0.01 | 14 | refused | the fixed-point 'w__0' drifts 0.0104 from the float run of the same graph (bound 0.005) |  | 0.23 |  | 0.31 | hand-back |
| `Q4.14`, step 0.01 | 18 | built | 0.00067 | 0.23 | 0.23 | 0.31 | 0.31 | hand-back |
| `Q4.8`, step 0.05 | 12 | refused | the fixed-point 'w__0' drifts 0.0134 from the float run of the same graph (bound 0.005) |  | 0.0056 |  | 0.0054 | hand-back |

A report, as students receive it ([`handouts/lms4_q8_16_lr01.report.txt`](handouts/lms4_q8_16_lr01.report.txt)):

```text
build: lms4_q8_16_lr01
format: Q8.16 (24 bits, 16 fraction bits)
step size lr: 0.01
float check: the weights, max_error 0.005
clocks: 601; the weights being learned change at clock 300

result: built
max_error_vs_float: w__0 0.000103613, w__1 0.000151157, w__2 9.88406e-05, w__3 0.000165033
weights at the last clock: -0.151077, 0.387878, -0.112534, 0.080475
growing: none

notes:
note: lms4_q8_16_lr01: a 24-bit multiply costs 4 18x18 blocks on ECP5 (plus adders); 18 bits or fewer costs one -- a narrower word helps wherever the float check still passes its bound
```

---

## 4. Setup

**Instructor machine**

    git clone https://github.com/tjamescouch/sel2rtl && cd sel2rtl
    pip install -e .
    python3 /path/to/lab03_lms4.py lab03_out

The driver takes a few seconds. It checks every result against pinned values and checks its own floating-point run of the learner against the compiler's on every passing build; it fails if either has changed. If it fails, update this document before teaching.

**Students** need only the handouts: `learn.sel`, the thirteen `*.report.txt` files, and the figures in [`handouts/`](handouts/). Hand out reports and reveal figures one at a time, after the prediction for that build has been made.

**Laptop variant (pure `sellab`):** students can open `sellab` inside this lab directory and replay any block from [`figures.txt`](figures.txt), or run the learner in floating point themselves at any step size:

```text
sel> :load handouts/learn.sel
sel> x = npz("lms_data.npz", "x")
sel> yt = npz("lms_data.npz", "yt")
sel> learn(x, yt, 0.05)
```

[`handouts/lms_runs.npz`](handouts/lms_runs.npz) holds the first weight's trace in the builds the figures use (`c` then the fraction bits then the step in hundredths, so `c16_05` is `Q8.16` at a step of 0.05), the float run's (`f20`, `f05`, `f01`), and the value that weight should hold at each clock (`aim`). Each has 602 entries: the starting value, then one a clock.

---

## 5. The 90 minutes

### 0 to 10: read the source as mathematics

Walk through `learn.sel`. Students identify:

- what the four registers hold;
- what one clock does to them;
- that nothing in the program says what the weights should become. That is only in the stream.

### 10 to 25: the build that is already in the repository

Hand out `Q8.16` at a step of 0.05. Built, error `8.2e-05`. Show the left panel of [`handouts/three_steps.png`](handouts/three_steps.png) with only the step-0.05 curve discussed: the first weight climbs to `0.6`, the weight being learned is swapped at clock 300, and the register follows it down to `-0.4`.

<img src="handouts/three_steps.png" width="760" alt="Left: the first weight against clock for three step sizes with the weight being learned drawn as a step from 0.6 to minus 0.4 at clock 300; the step of 0.2 reaches it within about 40 clocks, 0.05 approaches it by clock 300, and 0.01 has reached only about 0.37. Right, for the step of 0.01: the chip's distance to the weight being learned stays between 0.2 and 0.8, while its distance to the float run stays near one ten-thousandth">

Then narrow the word, as in Lab 01. `Q4.10` is refused (a drift of `0.005` in `w__1`, against a bound of `0.005`). `Q4.12` builds, with an error of `0.0013`.

So far this is Lab 01 again: fewer fraction bits, larger error, and a bound that draws the line.

### 25 to 45: a more careful learner

Tell the class someone wants a steadier learner, and cuts the step from `0.05` to `0.01`. Before handing anything out, ask for a prediction of how far the weights will be from `0.6, -0.3, 0.2, -0.5` after 300 clocks.

The pencil argument: each clock shrinks a weight's error, on average, by the factor `1 - lr * E[x^2]`, and for an input uniform in `[-1, 1]` that mean square is `1/3`. So the error decays with a time constant of `3 / lr` clocks:

| Step | Time constant | Predicted distance after 300 clocks, from `0.6` | Measured in the float run |
|---:|---:|---:|---:|
| 0.2 | 15 clocks | `6e-10` | `1.0e-08` |
| 0.05 | 60 clocks | `0.0039` | `0.0056` |
| 0.01 | 300 clocks | `0.22` | `0.23` |

Now hand out `Q8.16` at a step of 0.01. **Built**, with an error of `0.00017`.

Ask:

> The build passed, with an error of two parts in ten thousand. Has this chip learned the weights?

It has not. After 300 clocks its largest weight error is `0.23`. The first weight has reached `0.367`, where it should hold `0.6`. The report is correct, and it says nothing about that: the chip was compared with the float run, and the float run had not learned the weights either.

Show the right panel of the figure. The two curves are four orders of magnitude apart, and the build only ever looked at the lower one.

A sentence for students:

> The float check asks whether the chip is doing what the program says. It does not ask whether the program does what you wanted.

### 45 to 60: a faster learner, and a narrower word

Turn the step up to `0.2`. Hand out `Q4.10`: **built**, error `0.0024`. At a step of `0.05` this same word was refused.

Ask why a larger step tolerates a narrower word. Each update is the step times an error times an input. A larger step makes every update larger, so fewer of them fall below what the word can represent. This is Lab 00's stall again, now with a second way out of it.

Then `Q4.8` at the same step: refused, drift `0.00856`. The line has moved by two bits, not gone.

### 60 to 80: how close the chip gets

At a step of `0.2` the float run reaches the first weights to `1e-08`. Put the chip's distances on the board and withhold the last:

| Word | LSB | Chip to the first weights, at the flip |
|---|---:|---:|
| `Q4.10` | `0.00098` | `0.0014` |
| `Q4.12` | `0.00024` | `0.00024` |
| `Q4.14` | `0.000061` | ? |

Students predict `Q4.14`. Hand out the report and give the measured distance: **`4.9e-05`**, a little under one LSB.

Show [`handouts/the_floor.png`](handouts/the_floor.png):

<img src="handouts/the_floor.png" width="760" alt="Left: the first weight's distance from the weight being learned, on a log scale over the first 300 clocks at a step of 0.2; the float run keeps falling to about one hundred-millionth, while Q4.10, Q4.12, Q4.14 and Q8.16 each level off, at about 1.4e-3, 1e-4, 2.4e-5 and 9e-6. Right: the first 80 clocks, where the float run and the Q4.10 build are indistinguishable by eye as they rise to 0.6">

Read off the left panel:

- the float run keeps falling for all 300 clocks;
- each chip follows it, then goes flat. The first weight last changes at clock 98 in `Q4.10`, at clock 151 in `Q4.12` and `Q4.14`, and at clock 253 in `Q8.16`;
- where it goes flat is within an LSB or two of `0.6`: 1.4 LSB in `Q4.10`, 0.4 LSB in `Q4.12` and `Q4.14`, 0.6 LSB in `Q8.16`.

Two reasons, and students should find both. First, `0.6` is not a number any of these words can hold; `0.4` LSB away is the nearest one that `Q4.12` has. Second, once the weights are that close the prediction error is small, the update is the step times that error times an input, and it rounds to nothing. The chip does not always reach the nearest number: `Q4.10` stops 1.4 LSB out.

A sentence for students:

> In floating point the learner approaches its target for as long as you let it run. In fixed point it stops, about an LSB out, and stays.

### 80 to 90: exit ticket

Hand out the `Q4.12` report at a step of `0.01`. Students answer on paper:

1. Was the build refused or built? Quote the line.
2. Using the time constant, estimate how far the weights are from the first set at clock 300.
3. The report gives the weights at the last clock. The second set is `-0.4, 0.7, -0.2, 0.3`. Has the chip learned them?

Expected: built, error `0.0020`; about `0.22` (measured `0.23`); no, the report's last weights are `-0.15, 0.39, -0.11, 0.08`, about `0.31` from the second set at worst.

---

## 6. What students hand back

One page, using three reports: `Q4.10` and `Q4.14` at a step of `0.01`, and `Q4.8` at a step of `0.05`.

1. Classify each build. Quote the report line that supports each classification.
2. For the `Q4.14` build, give both distances from the table in section 1: the one the report states, and your estimate of the other. Say which one a customer cares about.
3. `Q4.14` at a step of `0.01` carries a `growing` note. In Lab 00 that note meant the reported error held only for a run of this length. Say whether the same caution applies here, and why.
4. A colleague proposes to fix the slow learner by running it ten times longer at the same step and the same word. Using both figures of this lab, say what will improve and what will not.

**Grading.** For question 2 the report gives `0.00067` and the estimate is about `0.22`. For question 4: the learner will get closer to the weights (the time constant is 300 clocks, so 3000 more is ten of them), but only until its updates round away, after which it stays about an LSB out however long it runs; and a longer run gives a growing gap more time to grow. A student who keeps the two distances apart has understood the lab. A student who reads the build's error as a measure of learning has not.

---

## 7. Instructor notes

- **The four right-hand columns of the results table are the driver's measurements, not the compiler's.** They come from the traces. The driver's own floating-point learner equals the compiler's float trace on every passing build, to `1e-9`, and it is that run which supplies the float columns for the refused builds.
- **The pencil prediction is a mean over inputs and the run is one stream.** It gives the right order for the two fast steps and is close for the slow one. Do not present it as exact; the table in section 5 shows how far off it was.
- **The first refusal reads "drifts 0.005 ... (bound 0.005)".** The drift is just over the bound and is printed to three figures. That is the compiler's message.
- **The refusals name different registers.** The check covers all four weights, and the message names one. I did not look into which.
- **The stall clocks and LSB distances in "how close the chip gets" are for the first weight only,** read from `lms_runs.npz`. The table's distances are the largest over the four weights, which is why `Q4.12` shows `0.00024` (one LSB) in the table and `0.4` LSB for the first weight.
- **No passing report in this lab carries a `stalled` note,** although the first weight plainly stops in the figure. I did not find out why the compiler does not flag it here; it may be that the float run has also all but stopped by then. Do not tell students that the absence of the note means the register kept moving.
- **The first report handed out carries a `growing` note** (`w__2`, in `Q8.16` at a step of `0.05`), as does `Q4.14` at a step of `0.01` (`w__1`). The hand-back asks about the second. If a student asks about the first in class, the answer is the same as in Lab 00: the reported error holds for a run of this length.
- **A step that is too large is not in this lab.** The learner becomes unstable somewhere above the steps used here; I did not build any such case.
- **There is no noise in the stream.** With noise the float run would not reach `1e-08` either, and the floor would be harder to see. That is a different lab.
- **Bit-exact is a separate claim.** Checking a build in the simulators was not done for this lab.

---

## 8. Checklist

- [ ] The driver runs and prints `all 13 results match the pinned values, and the driver's float run equals every passing build's`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `learn.sel`, the thirteen `*.report.txt` files, and the figures in `handouts/`.
- [ ] The two sets of weights are not on any slide before minute 25.
- [ ] The prediction for a step of `0.01` is collected before that report is handed out.
- [ ] The `Q4.14` distance is not on any slide before students predict it.
- [ ] If the simulators are mentioned, they have been run on these builds.

---

## 9. The driver

[`lab03_lms4.py`](lab03_lms4.py). It writes the source, the stream, one report per build, one trace file per passing build and `lms_runs.npz` into the folder it is given, along with the Verilog and JSON the compiler produces and a `summary.md` holding the table of section 3. Only the source, stream, reports, traces and `lms_runs.npz` are kept in [`handouts/`](handouts/).
