# SEL lab 01: the taps were right

## A solved filter, and the filter the hardware got

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in numerical methods, DSP, control, or hardware for ML.
**Prerequisites:** [Lab 00](../lab00-rosenbrock/README.md) (formats, refusals, reading a report). Students can read a sum and know what a filter's frequency response is. No Verilog.
**Tested against:** sel2rtl `2b8e020` (package version 0.5.3), run from a checkout; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24. The simulators (Icarus, owaveform) were not run, and neither was sel2rtl's no-overflow proof.

---

## 1. The claim

The solver recovers the filter's eight taps to nine decimal places. The hardware does not multiply by those taps. It multiplies by the nearest numbers its word can hold, and a build can pass while one of them is zero.

Students see this with **one source program** compiled twelve times. Between builds only the word format changes, except for two builds where the float check's bound is loosened and one where the input stream is.

### What the build can say

| What happened | What the build says | Where students see it |
|---|---|---|
| A sample of the input does not fit the word | Refused, naming the stream and the value | `Q1.8` |
| The result is too far from the float run | Refused, naming the register and the drift | `Q2.6`, `Q2.7` |
| The stream does not end in silence | Refused, saying how many trailing samples must be zero | `Q6.10` with a loud tail |
| It fits and is close enough | Built, with the error under the bound | `Q2.8` and wider |
| A solved constant rounded to zero | Built, with a note naming the constant | `Q2.4`, bound loosened to 0.25 |
| The word is wider than one multiplier block | Built, with a note giving the cost | `Q4.16` |

The fifth row is a note on a passing build. It is the point of the lab.

### Teaching objective in one sentence

Students should leave able to say which numbers a build actually multiplies by, where its error comes from, and why "the fit converged" and "the hardware is that filter" are different statements.

---

## 2. The source

An eight-tap FIR filter and the fit that finds its taps. Included in [`handouts/fir.sel`](handouts/fir.sel) (the driver also writes it for you).

```math
\begin{aligned}
\mathrm{fit}&=\arg\min_{h\in\mathbb R^8}\ \frac1T\sum_t\big(\mathrm{target}_t-\mathrm{fir}(x,h)_t\big)^2 \\
\mathrm{fir}(x,h)_t&=y_t=0\,y_{t-1}+\sum_{i=0}^{K}h_i\,x_{t-1-i},\qquad y_0=0
\end{aligned}
```

```sel
T = 300
K = 7

fir(x, h) = y
  where y[t: 0..T] = 0.0 * y[t-1] + (+[i: 0..K] (h[i] * x[t-1-i]))
        y[0] = 0

fit = @[h: [8]] (+[t] ((target[t] - fir(x, h)[t])^2)) / T
fit via lbfgs
```

```math
y_t=\sum_{i=0}^{7}h_i\,x_{t-1-i},\quad y_0=0,
\qquad
h^\star=\arg\min_{h\in\mathbb{R}^8}\ \frac{1}{T}\sum_{t}\big(\mathrm{target}_t-y_t(h)\big)^2
```

Things to know before class:

- **Two things happen, in two places.** `fit` is solved in software, in floating point, before any hardware exists. The compiler then writes the eight solved numbers into the datapath as constants.
- **`x` is the input stream and `target` is a measured response.** Both are in [`handouts/fir_data.npz`](handouts/fir_data.npz). `x` is 301 samples drawn uniformly from `[-1, 1]`; its last eight are zero (section 5 says why). `target` is `x` passed through the taps `0.08, 0.15, 0.22, 0.26, 0.22, 0.15, 0.08, 0.03`. Students are not told those taps. The fit recovers them: the largest difference in any build is under `1e-6` (the driver asserts it; the value seen was `3.9e-9`).
- **`y` is the only register the program names.** The past samples `x[t-1-i]` become a delay line of seven more registers.
- **`0.0 * y[t-1]` contributes nothing to the arithmetic.** The comment in sel2rtl's own copy of this program (`examples/slice/fir.sel`) gives the reason: a definition that reads none of its own past is a map, not a recurrence, and SEL refuses to run it as one. In hardware it is a ninth multiplier, by the constant zero.
- **`K = 7` and `0..K` includes both ends:** eight taps.

---

## 3. Formats

Convention as in Lab 00: `Qm.n` has `m` integer bits including the sign and `n` fraction bits; the LSB is `2^-n` and the range is `[-2^(m-1), 2^(m-1) - 2^-n]`.

### Measured results

Produced by the driver in section 9. The float check is on register `y`, with `max_error = 0.02` unless the row says otherwise.

| Build | Bits | LSB | Result | Error vs float in `y`, or refusal | Taps that became zero | Used |
|---|---:|---:|---|---|---|---|
| `Q1.8` | 9 | `2^-8` | refused | stream 'x' reaches 0.9996060565703964, which does not fit Q1.8 |  | in class |
| `Q2.6` | 8 | `2^-6` | refused | the fixed-point 'y' drifts 0.0373 from the float run of the same graph (bound 0.02) |  | in class |
| `Q2.8` | 10 | `2^-8` | built | 0.010 (2.6 LSB) | none | in class |
| `Q2.10` | 12 | `2^-10` | built | 0.0026 (2.6 LSB) | none | in class |
| `Q6.10` | 16 | `2^-10` | built | 0.0026 (2.6 LSB) | none | in class |
| `Q6.10`, loud tail | 16 | `2^-10` | refused | reads 'x' up to 8 steps back, and SEL indexes a stream cyclically where the hardware's pre-history is zeros |  | in class |
| `Q2.12` | 14 | `2^-12` | built | 0.00071 (2.9 LSB) | none | in class, predicted first |
| `Q2.4`, bound 0.25 | 6 | `2^-4` | built | 0.19 (3.1 LSB) | `h[7]` | in class |
| `Q2.7` | 9 | `2^-7` | refused | the fixed-point 'y' drifts 0.0231 from the float run of the same graph (bound 0.02) |  | exit ticket |
| `Q2.14` | 16 | `2^-14` | built | 0.00018 (2.9 LSB) | none | hand-back |
| `Q4.16` | 20 | `2^-16` | built | 3.3e-05 (2.2 LSB) | none | hand-back |
| `Q2.3`, bound 0.25 | 5 | `2^-3` | refused | the fixed-point 'y' drifts 0.358 from the float run of the same graph (bound 0.25) |  | hand-back |

### Where the error comes from

For each build that passed, the driver computes the filter three more times in its own arithmetic, turning on one rounding at a time. Each column is the largest difference from the float run over the whole stream, in LSBs of that build's word. The last column is the hardware: the driver requires its own integers to equal the compiler's trace on every clock, and they do.

| Build | Samples rounded | and taps rounded | and products rounded (the hardware) | Taps in the datapath, in LSBs |
|---|---:|---:|---:|---|
| `Q2.4`, bound 0.25 | 0.43 | 1.87 | 3.08 | 1 2 4 4 4 2 1 0 |
| `Q2.8` | 0.31 | 1.69 | 2.65 | 20 38 56 67 56 38 20 8 |
| `Q2.10` | 0.42 | 1.49 | 2.64 | 82 154 225 266 225 154 82 31 |
| `Q6.10` | 0.42 | 1.49 | 2.64 | 82 154 225 266 225 154 82 31 |
| `Q2.12` | 0.30 | 1.25 | 2.93 | 328 614 901 1065 901 614 328 123 |
| `Q2.14` | 0.37 | 1.80 | 2.94 | 1311 2458 3604 4260 3604 2458 1311 492 |
| `Q4.16` | 0.39 | 1.09 | 2.17 | 5243 9830 14418 17039 14418 9830 5243 1966 |

The columns are maxima of cumulative effects, so they do not add: read them as "with this much rounding switched on, the worst clock was this far off".

A sample report, as students receive it ([`handouts/fir8_q2_8.report.txt`](handouts/fir8_q2_8.report.txt)):

```text
build: fir8_q2_8
format: Q2.8 (10 bits, 8 fraction bits)
float check: register y, max_error 0.02
stream: 301 samples, last 8 samples zero

result: built
max_error_vs_sel: 0.0103348  (bound 0.02)
max_error_vs_float: 0.0103348  (2.65 LSB)
solved taps h: 0.080000, 0.150000, 0.220000, 0.260000, 0.220000, 0.150000, 0.080000, 0.030000
taps in the datapath (times 2^-8): 20, 38, 56, 67, 56, 38, 20, 8

notes:
(none)
```

---

## 4. Setup

**Instructor machine**

    git clone https://github.com/tjamescouch/sel2rtl && cd sel2rtl
    pip install -e .
    python3 /path/to/lab01_fir8.py lab01_out

The driver takes about five seconds. It checks every result against pinned values, and checks its own model of the datapath against every passing build's trace; it fails if either has changed. If it fails, update this document before teaching.

**Students** need only the handouts: `fir.sel`, the twelve `*.report.txt` files, and the figures in [`handouts/`](handouts/). Hand out reports and reveal figures one at a time, after the prediction for that build has been made.

**Laptop variant (pure `sellab`):** students can open `sellab` inside this lab directory and replay any block from [`figures.txt`](figures.txt). The fit runs on their machine:

```text
sel> :load handouts/fir.sel
sel> x = npz("fir_data.npz", "x")
sel> target = npz("fir_data.npz", "target")
sel> fit
sel> :use handouts
```

`:use handouts` binds each passing build's trace: `y8`, `y12`, `y14`, `y16` and `y4` by fraction bits, `y_q2_10` and `y_q6_10` where two builds share a fraction, and `float_y`. A trace has 302 entries: the starting value, then one for each of the 301 samples. `fir(x, fit)` has 301, so the last trace entry has no partner; `figures.txt` drops it before comparing.

---

## 5. The 90 minutes

### 0 to 10: read the source as mathematics

Walk through `fir.sel`. Students identify:

- what is solved and what is given;
- which line becomes hardware and which never leaves the laptop;
- how many multiplications one clock needs (nine: eight taps and the zero).

### 10 to 25: three refusals, three reasons

Hand out `Q1.8`:

    stream 'x' reaches 0.9996060565703964, which does not fit Q1.8; refusing the build

`Q1.8` tops out at `1 - 2^-8 = 0.99609`. In Lab 00 a constant did not fit. Here it is the data: nothing is wrong with the program.

Then `Q2.6`. The data fits. The build is still refused:

    the fixed-point 'y' drifts 0.0373 from the float run of the same graph (bound 0.02); refusing the build

Then `Q6.10` with one sample changed: the last sample of `x` is `0.5` instead of zero.

    'fir8_q6_10_loud' reads 'x' up to 8 steps back, and SEL indexes a stream cyclically where the hardware's pre-history is zeros: the last 7 samples of 'x' must be zero for the two answers to agree on every step

Ask what this refusal is protecting. At clock 1 the filter reads samples from before the stream began. The hardware's delay line holds zeros there. SEL, asked for `x[-1]`, wraps round to the end of the stream. If the end of the stream is silent, both read zero and the check compares like with like; if it is not, the float run and the hardware are computing different things, and an error figure between them would mean nothing.

Stay here until someone can say:

> Two of these refusals say the hardware would be wrong. The third says the comparison would be.

### 25 to 40: the taps that were built

Hand out `Q2.8`. It builds, under the bound. Students find two lines in the report:

    solved taps h: 0.080000, 0.150000, 0.220000, 0.260000, 0.220000, 0.150000, 0.080000, 0.030000
    taps in the datapath (times 2^-8): 20, 38, 56, 67, 56, 38, 20, 8

Have them convert one. `0.08 * 256 = 20.48`, which is stored as `20`, which is `0.078125`. The fit was right to nine places and the first tap is off in the third.

Then ask what the build's error of `0.0103` is measured in. It is `2.65` LSBs of `Q2.8`.

### 40 to 60: the error is a few LSBs, in every word

Put two measured errors on the board and withhold the third:

| Fraction bits | LSB | Error vs float |
|---:|---:|---:|
| 8 | `2^-8` | 0.0103 |
| 10 | `2^-10` | 0.00257 |
| 12 | `2^-12` | ? |

Students predict the `Q2.12` error. Two more bits divided it by 4.0, so the guess is about `0.00064`. Hand out the report: **0.000715**, which is 2.93 LSBs, where the first two were 2.65 and 2.64.

Then show the second table of section 3 and ask where a few LSBs come from. There are three roundings:

- each sample of `x` is rounded to the word: at most half an LSB each, weighted by the taps, whose magnitudes sum to `1.19`. At most `0.6` LSB;
- each tap is rounded to the word: at most half an LSB each, times a sample no larger than 1. At most `4` LSB over eight taps;
- each of the eight products is rounded back to the word: at most half an LSB each. At most `4` LSB.

So the output can never be more than about `8.6` LSB from the float run, whatever the stream. On this stream it was between 2.2 and 3.1.

Contrast with Lab 00, in one sentence:

> There, the error grew as the run went on. Here nothing feeds back, so it cannot: the output is never more than a few LSBs out, on the first clock or the last.

Show the right-hand panel of [`handouts/output_and_gap.png`](handouts/output_and_gap.png): four flat bands, a fixed distance apart.

<img src="handouts/output_and_gap.png" width="760" alt="Left: the filter's output over the first 60 clocks, with Q2.8 lying on the float curve and Q2.4 visibly stepping around it; right: the gap to the float run on a log scale for Q2.4, Q2.8, Q2.12 and Q4.16, four level bands about a factor of 16 apart">

### 60 to 70: what the integer bits bought

Hand out `Q2.10` and `Q6.10` together. One is 12 bits wide and the other 16. Students compare the reports: the same error, `0.00257`, and the same eight integers in the datapath.

Ask why four more bits changed nothing. The output can never exceed the sum of the taps' magnitudes times the largest sample: `1.19`. `Q2` holds `[-2, 2)`. The four extra bits sit above anything the filter can produce.

Then ask which word a designer with a bound of `0.02` should choose from the table. `Q2.8`: ten bits.

### 70 to 80: passing is not arriving

Tell the story plainly. Someone wants a six-bit filter, `Q2.4`. At the bound of `0.02` the build is refused (its error is `0.193`). So they loosen the bound to `0.25`. Hand out that report: **built**. Students read the note:

    note: fir8_q2_4: [0.03000000165775649] round(s) to zero in Q2.4; the float checks judge the result

and the datapath line:

    taps in the datapath (times 2^-4): 1, 2, 4, 4, 4, 2, 1, 0

Ask:

> The build passed. How many taps does this filter have?

Seven. The last one is a multiplication by zero. The middle three are now equal, where the measured system's were `0.22, 0.26, 0.22`.

Then show [`handouts/taps_as_built.png`](handouts/taps_as_built.png):

<img src="handouts/taps_as_built.png" width="760" alt="Left: the eight solved taps with the Q2.8 taps lying on them and the Q2.4 taps visibly displaced, the last at zero; right: gain against frequency, where the Q2.8 filter follows the solved one and the Q2.4 filter passes about 0.125 at the highest frequency where the solved filter passes about 0.01">

The right-hand panel is the filter's gain at each frequency. At the highest frequency a sampled signal can carry, the solved filter passes `0.01` of the input; the `Q2.4` filter passes `0.125` (students can check both by summing the taps with alternating signs: `2/16`). It lets through twelve times as much of what the filter exists to remove.

A sentence for students:

> The error bound compared outputs on one stream. It said nothing about which filter was built.

### 80 to 90: exit ticket

Hand out nothing yet. Students answer on paper:

1. From the law in this lab, estimate the error of a `Q2.7` build. Will it pass a bound of `0.02`?
2. What would its datapath multiply by in place of `0.03`?

Then hand out the `Q2.7` report and let them mark their own.

Expected: a few LSBs of `2^-7` is between `0.017` and `0.024`, which straddles the bound, so the honest answer to the first question is that the law cannot say. Measured: refused, drift `0.0231`. For the second: `0.03 * 128 = 3.84`, stored as `4`, which is `0.03125`.

---

## 6. What students hand back

One page, using the `Q2.14`, `Q4.16` and `Q2.3` reports.

1. For each format, give the LSB and the signed range.
2. Classify each build using the table in section 1. Quote the report line that supports each classification.
3. The `Q2.3` build was refused even at the loosened bound. Without running anything, write down the eight integers its datapath would have multiplied by, and say how many taps that filter has.
4. `Q4.16` carries a note about cost. The filter has nine multiplications. Using the note, compare what `Q4.16` and `Q2.14` cost, and say what the extra bits bought in error.
5. A colleague says: "The fit converged to nine decimal places and the build passed, so the hardware is the measured filter." Write two sentences in reply.

**Grading.** Grade the classification and the reasoning. For question 3 the integers are `1, 1, 2, 2, 2, 1, 1, 0`. A student who separates the three things (how well the taps were solved, which taps were built, how far the output was on this stream) has understood the lab. A student who says a converged fit guarantees the filter has not.

---

## 7. Instructor notes

- **How the hardware rounds was read off the generated Verilog and then checked.** Taps and samples are rounded to the nearest LSB. Each product has half an LSB added and is then shifted, which is rounding to nearest. The driver's integer model built from that reading equals the compiler's trace on every clock of all seven passing builds. If a compiler change breaks that, the driver fails and the second table of section 3 must be redone.
- **The "few LSBs" figure belongs to this stream.** The bound of about 8.6 LSB holds for any stream in `[-1, 1]`; the measured 2.2 to 3.1 is what this one produced. I did not try other streams. Do not teach 2.6 as a constant.
- **`Q2.4` at the bound of 0.02 is not in the handouts.** It was run while preparing the lab and was refused with a drift of `0.193`, as the loosened build's error implies.
- **The refusal for the loud tail says seven samples and the driver zeroes eight.** The message is quoted as printed. I did not work out which count is the tight one.
- **The `Q1.8` refusal prints the sample to sixteen digits.** That is the compiler's message, not a rounding choice in this lab.
- **The gain figures are computed from the taps**, in sellab, by the recipe in `figures.txt`. They are not measured on the hardware's output.
- **No overflow is not shown here.** sel2rtl's README says its `fir8` build has a proof that the registers cannot overflow for any input in `[-1, 1]`. That proof was not run for this lab; the argument in "what the integer bits bought" is the pencil version, for the output only.
- **Bit-exact is a separate claim.** Each build also writes `NAME.v` and `NAME_tb.v`. Checking a build in the simulators was not done for this lab. If you say "the simulators agree", run it first.

---

## 8. Checklist

- [ ] The driver runs and prints `all 12 results match the pinned values, and the driver's model equals every passing build's trace`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `fir.sel`, the twelve `*.report.txt` files, and the figures in `handouts/`.
- [ ] Reports and figures are revealed one at a time, after each prediction.
- [ ] The `Q2.12` error is not on any slide before students predict it.
- [ ] The true taps are not on any slide before the fit is discussed.
- [ ] If the simulators are mentioned, they have been run on these builds.

---

## 9. The driver

[`lab01_fir8.py`](lab01_fir8.py). It writes the source, the data, one report per build and one trace file per passing build into the folder it is given, along with the Verilog and JSON the compiler produces and a `summary.md` holding both tables of section 3. Only the source, data, reports and traces are kept in [`handouts/`](handouts/).
