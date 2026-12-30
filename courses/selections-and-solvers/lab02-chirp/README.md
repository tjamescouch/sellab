# Selections and solvers, lab 02: what the fit left over

## A fit can be converged, unique, and wrong about what it measured

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students who will fit a model to data.
**Prerequisites:** [lab 00](../lab00-wells/README.md) and [lab 01](../lab01-optimizers/README.md).
**Tested against:** sel at commit `b264961` (its main branch), which wrote the handouts, and at `49f054a` (a working checkout), with the same numbers on both and one difference in wording, given in the instructor notes; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

Labs 00 and 01 asked whether the solver found the minimum of the objective. This lab asks a question the solver cannot be asked at all: whether the objective was the right one. A fit can converge, be certified, and give the same answer from every start, and still describe the data badly, because the model had no way to describe them well. The evidence is in what the fit leaves over.

Students see this with **one signal** fitted twice: with one decaying oscillation, then with two.

### Three converged fits

| Fit | Says | What it leaves over | What that shows |
|---|---|---|---|
| One mode | converged, the same from five starts | rms 0.167, swinging at 5.1 rad/s | the model is missing something, and the leftover says what |
| Two modes | converged | rms 0.028, swinging at 17 rad/s | only the small ripple is left |
| Two modes, second frequency started at 17 | converged | rms 0.165, swinging at 5.1 rad/s | lab 00 again: the wrong valley, and the leftover shows that too |

### Teaching objective in one sentence

Students should leave able to tell a solver's failure from a model's, and in the habit of drawing what a fit leaves over before quoting any number it produced.

---

## 2. The source

Included in [`handouts/chirp.sel`](handouts/chirp.sel) (the driver also writes it for you). It is `chirp.sel` from sel's gallery, less the three lines at its end that draw its picture.

```math
\begin{aligned}
\mathrm{one}&=\arg\min_{a,b,d,w}\ \sum_i\big(y_i-\mathrm{mode}(a,b,d,w)_i\big)^2 \\
\mathrm{two}&=\arg\min_{a,b,d,w,\,p,q,e,z}\ \sum_i\big(y_i-\mathrm{mode}(a,b,d,w)_i-\mathrm{mode}(p,q,e,z)_i\big)^2 \\
\mathrm{mode}(a,b,d,w)_i&=e^{-d\,t_i}\big(a\cos(w\,t_i)+b\sin(w\,t_i)\big)
\end{aligned}
```

```sel
t = linspace(0.0, 12.0, 160)
y[i] = exp(-0.18 * t[i]) * cos(2.6 * t[i])
     + 0.42 * exp(-0.12 * t[i]) * sin(5.1 * t[i])
     + 0.04 * sin(17.0 * t[i])

mode(a, b, d, w)[i] = exp(-d * t[i]) * (a * cos(w * t[i]) + b * sin(w * t[i]))

one = @[a: R, b: R, d: R, w: R] +[i] (y[i] - mode(a, b, d, w)[i])^2
one via lbfgs >> newton start a: 1.0, b: 0.0, d: 0.15, w: 2.5

two = @[a: R, b: R, d: R, w: R, p: R, q: R, e: R, z: R]
        +[i] (y[i] - mode(a, b, d, w)[i] - mode(p, q, e, z)[i])^2
two via lbfgs >> newton start a: 1.0, b: 0.0, d: 0.15, w: 2.5, p: 0.0, q: 0.3, e: 0.15, z: 5.0
```

```math
\begin{aligned}
y_i&=e^{-0.18\,t_i}\cos(2.6\,t_i)+0.42\,e^{-0.12\,t_i}\sin(5.1\,t_i)+0.04\,\sin(17\,t_i)\\
m_i(a,b,d,w)&=e^{-d\,t_i}\big(a\cos(w\,t_i)+b\sin(w\,t_i)\big)\\[4pt]
\text{one}&=\arg\min_{a,b,d,w}\ \sum_i\big(y_i-m_i(a,b,d,w)\big)^2\\
\text{two}&=\arg\min_{a,b,d,w,\,p,q,e,z}\ \sum_i\big(y_i-m_i(a,b,d,w)-m_i(p,q,e,z)\big)^2
\end{aligned}
```

Things to know before class:

- **The signal is made, not measured, so the right answer is known.** It is a decaying oscillation at 2.6 rad/s (amplitude 1, decay 0.18), a second at 5.1 rad/s (amplitude 0.42, decay 0.12), and a ripple at 17 rad/s of amplitude 0.04 that does not decay. Students should not be told this until minute 50.
- **`mode` is one decaying oscillation** with four numbers: two amplitudes, a decay rate and a frequency.
- **`one` and `two` are two different questions about the same data.** Each is a sum of squares of what the model fails to explain.
- **Neither model can represent the ripple exactly**: a `mode` with decay zero could, but `two` has spent both of its modes.

---

## 3. Measured results

Produced by the driver in section 9. "Leftover" is the signal less the fitted model; the driver rebuilds it in numpy and checks that its sum of squares is the objective sel reported, to `1e-9`.

| Solve | What changed | Fitted numbers | Objective | Leftover, rms | Leftover strongest at |
|---|---|---|---:|---:|---:|
| `one` | as given | `a 1.176, b 0.003, d 0.216, w 2.604` | 4.4677 | 0.1671 | 5.10 rad/s |
| `one` | start `w: 1.0` | the same | 4.4677 | 0.1671 | 5.10 rad/s |
| `one` | start `w: 4.0` | the same | 4.4677 | 0.1671 | 5.10 rad/s |
| `one` | start `w: 8.0` | the same | 4.4677 | 0.1671 | 5.10 rad/s |
| `one` | start `w: 17.0` | the same | 4.4677 | 0.1671 | 5.10 rad/s |
| `two` | as given | `a 1.002, b 0.000, d 0.180, w 2.600, p 0.002, q 0.420, e 0.120, z 5.099` | 0.1271 | 0.0282 | 17.00 rad/s |
| `two` | start `z: 17.0` | `a 1.174, b 0.003, d 0.216, w 2.604, p -0.012, q 0.036, e -0.001, z 17.042` | 4.3517 | 0.1649 | 5.10 rad/s |

All seven report `converged` and a strict local minimum.

**What the one-mode fit got wrong.** The signal's first mode has amplitude 1 and decay 0.18. The one-mode fit reports 1.176 and 0.216: eighteen and twenty per cent off, with the frequency right to 0.004. With the second mode in the model the same two numbers come out as 1.002 and 0.180.

**What the two-mode fit leaves.** An rms of 0.0282. A sine of amplitude 0.04 has rms `0.04 / sqrt(2) = 0.0283`.

What sel prints for the one-mode fit as given ([`handouts/one.witness.txt`](handouts/one.witness.txt)):

```text
one via lbfgs >> newton start a: 1.0, b: 0.0, d: 0.15, w: 2.5

argmin one: objective 4.46772 via lbfgs >> newton
  converged in 1 iterations, gradient norm 1.50e-14
  a = 1.17605
  b = 0.00343496
  d = 0.216017
  w = 2.60381
  note: a strict local minimum: the Hessian at the solution is positive definite; global optimality is still not checked; the objective is a sum of squares, zero only where every squared term vanishes: it is 4.5, a residual 0.8 of its size at the start -- a best fit, not a solution of them
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab02_chirp.py lab02_out

The driver takes about 15 seconds. It checks all seven results against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `chirp.sel`, the seven `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** students open `sellab` inside this lab directory:

```text
sel> :load handouts/chirp.sel
sel> one
sel> two
sel> two via lbfgs >> newton start a: 1.0, b: 0.0, d: 0.15, w: 2.5, p: 0.0, q: 0.3, e: 0.15, z: 17.0
sel> two
```

[`handouts/chirp_runs.npz`](handouts/chirp_runs.npz) holds what the figures draw: `t`, `y`, `freq`, and for each solve named in [`lab02_chirp.py`](lab02_chirp.py) its fit, its leftover and the leftover's strength at each frequency (`fit_one`, `left_one`, `strength_one` and so on). The strength at a frequency is the size of the leftover's correlation with a wave of that frequency, divided by the number of samples.

---

## 5. The 90 minutes

### 0 to 10: read the source

Walk through `chirp.sel`. Students identify the data, the model, and the two questions. Tell them only that `y` is a recorded signal; do not walk through its three terms.

### 10 to 25: the one-mode fit

Run `one`, or hand out its answer. Converged, gradient `1.5e-14`, a strict local minimum.

Apply lab 00's remedy: try other starts. Hand out the four other answers, started at frequencies 1, 4, 8 and 17. All five agree to every printed figure.

Ask:

> Converged, certified, and the same from five starts. Lab 00 said that is what to check. Report the decay rate of this signal.

Let them write `0.216`. Then ask how sure they are, and what else they would want to see. Do not show the picture yet. If the class's sel prints the longer note, have a student read its last clause: "a best fit, not a solution of them".

### 25 to 40: what is left over

Show [`handouts/one_mode.png`](handouts/one_mode.png):

<img src="handouts/one_mode.png" width="760" alt="Left: the signal as dots, a decaying oscillation with a visible wobble, and the one-mode fit as a smooth decaying wave through the middle of them. Right: the signal less the fit, a clean decaying oscillation of amplitude about 0.4 at roughly twice the fit's frequency">

The left panel looks like a reasonable fit through scattered points. The right panel is what the left one hides: the leftover is itself a clean decaying oscillation. Scatter does not look like that.

Ask what a leftover should look like if the model were complete. Then have students estimate the leftover's frequency from the picture by counting its large swings: about ten between `t = 0` and `t = 12`, so near 5 rad/s.

A sentence for students:

> The solver answered the question it was given. The leftover is where you find out whether it was the right question.

### 40 to 55: two modes

Run `two`. Show [`handouts/what_is_left.png`](handouts/what_is_left.png):

<img src="handouts/what_is_left.png" width="760" alt="Left: how strongly each leftover swings at each frequency. After one mode there is a tall peak at 5.1 rad/s and a small one at 17; after two modes only the small peak at 17 remains. Right: the two leftovers against time on one scale: the one-mode leftover a decaying oscillation of amplitude 0.4, the two-mode leftover a steady fine ripple of amplitude 0.04">

Left: the strength of each leftover by frequency. The one-mode leftover has a tall peak at 5.1. With the second mode in the model that peak is gone and a small one at 17 remains; it was there all along, under the first.

Now show the three terms of `y` in the source, and compare:

| | True | One mode | Two modes |
|---|---:|---:|---:|
| First amplitude | 1 | 1.176 | 1.002 |
| First decay | 0.18 | 0.216 | 0.180 |
| First frequency | 2.6 | 2.604 | 2.600 |

The decay rate the class reported at minute 25 was twenty per cent off. Nothing the solver printed could have said so. Ask why the frequency came out right and the decay did not.

### 55 to 70: the leftover of the leftover

The two-mode leftover has rms 0.0282 and swings at 17 rad/s. Ask whether to add a third mode.

This is a judgement, and the class should argue it. For: the leftover still has structure, a single clean frequency. Against: it is a seventh of the size of anything fitted so far, and the two-mode fit already returns the true numbers to three places. Ask what each side would need to know about where the data came from. If the ripple is mains hum in the instrument, a third mode would be fitting the instrument.

### 70 to 80: lab 00 comes back

Change one number in the last line: start the second frequency at 17 in place of 5. Hand out that answer: converged, a strict local minimum, objective 4.35.

Show [`handouts/wrong_valley.png`](handouts/wrong_valley.png):

<img src="handouts/wrong_valley.png" width="760" alt="Left: the leftover of the two-mode fit started with its second frequency at 17: a decaying oscillation of amplitude about 0.4, as after the one-mode fit. Right: its strength by frequency, a tall peak at 5.1 and nothing at 17, against the two-mode fit as given, which has only the small peak at 17">

The second mode has spent itself on the ripple (frequency 17.04, amplitude 0.036) and the 5.1 rad/s oscillation is back in the leftover. Two failures now give the same symptom:

| | Objective | Leftover swings at | Cause |
|---|---:|---:|---|
| `one` | 4.4677 | 5.1 | the model cannot hold the second oscillation |
| `two`, started at 17 | 4.3517 | 5.1 | the model can, and the solver stopped in another valley |

Ask how to tell them apart. Other starts move the second and cannot move the first.

### 80 to 90: exit ticket

Students answer on paper:

1. A fit reports `converged` and gives the same answer from every start you try. Name something that can still be wrong with the numbers it reports.
2. What would you draw to find out?
3. The two-mode fit started at 17 has a lower objective than the one-mode fit (4.35 against 4.47). Is it a better description of the signal? Use the fitted numbers.

Expected: the model may be unable to describe the data, so the numbers are the best values of the wrong thing. Draw the leftover, against time and by frequency. For the third: barely; its first mode is the one-mode fit's (1.174, 0.216 against 1.176, 0.216), still eighteen and twenty per cent off, and what it gained it gained by fitting the ripple.

---

## 6. What students hand back

One page, using the table in section 3 and the three figures.

1. State what the one-mode fit's answer claimed, and what it did not. Quote the line.
2. The one-mode fit's frequency is right to 0.004 and its decay rate is off by twenty per cent. Explain, from the right-hand panel of `one_mode.png`, how a missing oscillation could bias a decay rate.
3. Two different faults in this lab left the same leftover. For each, say what you would change to fix it, and which of lab 00's checks would have found it.
4. You fit a model with two hundred numbers to ten thousand measurements, and the solver reports converged. Describe the first two pictures you would draw.

**Grading.** For question 3: a richer model fixes the first and no number of starts would find it; another start fixes the second and several starts would find it. For question 4, look for the leftover against whatever the data were ordered by, and some view of whether it has structure (by frequency, or against a variable the model used). Grade the reasoning in question 2 generously: any account in which the fit bends its one decay to absorb part of what it cannot represent is acceptable. A student who quotes the objective as evidence of a good fit has missed the lab.

---

## 7. Instructor notes

- **The handouts were written by sel's main branch.** Its note ends "the objective is a sum of squares, zero only where every squared term vanishes: it is 4.5, a residual 0.8 of its size at the start -- a best fit, not a solution of them". The working checkout at `49f054a` prints the same numbers and stops the note at "global optimality is still not checked". The driver pins the numbers and passes on both.
- **Do not oversell that clause.** It says the squares did not all vanish. It appears on the two-mode fit as given as well ("it is 0.13, a residual 0.2 of its size at the start"), which is the good fit of this lab. It tells students that something is left; it does not tell them what, or whether it matters. The picture does.
- **Why the decay is biased was not measured.** The guide asks students to explain it and accepts any reasonable account. I did not isolate the cause.
- **"The same from five starts" is five starts.** They differ only in the starting frequency: 1, 2.5, 4, 8 and 17. I did not search further, and a start far enough away may well end elsewhere.
- **The third mode is not in the lab.** I did not fit one. Minute 55 is a discussion, and the table gives no result for it.
- **The two-mode fit started at 17 has decay `e = -0.001`,** a mode that very slightly grows. That is the fit reporting, correctly, that the ripple does not decay.
- **The strength-by-frequency curve is the driver's, in numpy,** on a grid every 0.05 rad/s from 0.5 to 25. The peaks are read off that grid.

---

## 8. Checklist

- [ ] The driver runs and prints `all 7 results match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `chirp.sel`, the seven `*.witness.txt` files, and the figures in `handouts/`.
- [ ] The three terms of `y` are not explained before minute 40.
- [ ] The class has written down a decay rate before any picture of the leftover is shown.

---

## 9. The driver

[`lab02_chirp.py`](lab02_chirp.py). It needs only sel (which comes with sellab) and numpy. It writes the source, one file per solve holding what sel printed, and `chirp_runs.npz` into the folder it is given, along with a `summary.md` holding the table of section 3.
