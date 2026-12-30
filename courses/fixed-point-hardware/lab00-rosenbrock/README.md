# SEL lab 00: one program, ten word formats

## What a fixed-point build tells you, and what it doesn't

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in numerical methods, DSP, control, or hardware for ML.
**Prerequisites:** students can read a gradient and a recurrence, and know what floating-point precision is. No Verilog and no prior SEL.
**Tested against:** sel2rtl `ef88958` (package version 0.4.0), installed from a checkout. Every number in this lab was produced by the driver in section 9 on 2026-12-23. The simulators (Icarus, owaveform) were not run.

---

## 1. The claim

A fixed-point build can be refused, or it can pass. A pass does not mean the hardware reaches the answer the floating-point program reaches.

Students see this with **one source program** compiled at different word formats. Nothing else changes between builds.

### What the build can say

| What happened | What the build says | Where students see it |
|---|---|---|
| A constant does not fit the word | Refused, naming the constant | `Q6.10` |
| The result is too far from the float run | Refused, naming the register and the drift | `Q8.8` |
| It fits and is close enough | Built, with `max_error_vs_sel` under the bound | `Q8.12` and wider |
| A register stopped while the float run kept moving | Built, with a `stalled` note giving the clock | `Q8.12` to `Q8.26` |
| The gap to the float run is still widening | Built, with a `growing` note | `Q8.12`, `Q8.16`, `Q7.13` |

The last two are notes on a passing build. They are the point of the lab.

### Teaching objective in one sentence

Students should leave able to read a build report and say which of these happened, and to explain why "it passed" and "it arrived" are different statements.

---

## 2. The source

Gradient descent on a Rosenbrock function, written as a recurrence. Included in [`handouts/rosen.sel`](handouts/rosen.sel) (the driver also writes it for you).

```math
\begin{aligned}
x_t&=x_{t-1}-0.008\,\big(0\,d_{t-1}-2\,(1-x_{t-1})-40\,x_{t-1}\,(y_{t-1}-x_{t-1}^2)\big),\qquad x_0=-1 \\
y_t&=y_{t-1}-0.008\,\big(0\,d_{t-1}+20\,(y_{t-1}-x_{t-1}^2)\big),\qquad y_0=1,\qquad t=0,\dots,N
\end{aligned}
```

```sel
N = 4000

rosen(d) = x
  where x[t: 0..N] = x[t-1] - 0.008 * (0.0 * d[t-1] - 2 * (1 - x[t-1]) - 40 * x[t-1] * (y[t-1] - x[t-1] * x[t-1]))
        y[t: 0..N] = y[t-1] - 0.008 * (0.0 * d[t-1] + 20 * (y[t-1] - x[t-1] * x[t-1]))
        x[0] = -1
        y[0] = 1
```

```math
\begin{aligned}
x_t&=x_{t-1}-0.008\,\big(-2\,(1-x_{t-1})-40\,x_{t-1}\,(y_{t-1}-x_{t-1}^2)\big)\\
y_t&=y_{t-1}-0.008\cdot 20\,(y_{t-1}-x_{t-1}^2),\qquad x_0=-1,\ y_0=1,\qquad t=0,\dots,N
\end{aligned}
```

Things to know before class:

- **This is the `b = 10` Rosenbrock function**, not the classic `b = 100`:

  `f(x, y) = (1 - x)^2 + 10 (y - x^2)^2`

  Its gradient is `df/dx = -2 (1 - x) - 40 x (y - x^2)` and `df/dy = 20 (y - x^2)`, which is what the two lines compute. The minimum is at `(1, 1)`.
- **`0.008` is the step size**, not the size of an update. The update is `0.008` times the gradient, and the gradient shrinks as the run approaches the minimum.
- **`x` and `y` become registers.** The constants `0.008`, `2`, `40` and `20` are baked into the datapath.
- **`d` is an input stream of zeros.** The `0.0 * d[t-1]` terms contribute nothing to the arithmetic. As far as I can tell they are there because the build takes a stream input; check this before explaining it to students.
- **The run is 4000 clocks**, starting from `(-1, 1)`. The float run ends at about `(0.9999987, 0.9999973)`.

---

## 3. Formats

Convention for this lab: `Qm.n` has `m` integer bits including the sign and `n` fraction bits. The word is `m + n` bits wide.

- LSB: `2^-n`
- Range: `[-2^(m-1), 2^(m-1) - 2^-n]`

This matches what the compiler prints. Other texts leave the sign bit out of `m`; say so once.

### Measured results

Produced by the driver in section 9. The float check is on register `x` with `max_error = 0.05`.

| Format | Bits | LSB | Build | Error vs float in `x`, or refusal | `x` last changes at clock | Growing gap | Used |
|---|---:|---:|---|---|---:|---|---|
| `Q6.10` | 16 | `2^-10` | refused | the constant 40.0 in the equations does not fit Q6.10 |  |  | in class |
| `Q8.8` | 16 | `2^-8` | refused | the fixed-point 'x' drifts 0.289 from the float run of the same graph (bound 0.05) |  |  | in class |
| `Q8.12` | 20 | `2^-12` | built | 0.022 | 919 | x, y | in class |
| `Q8.16` | 24 | `2^-16` | built | 0.0014 | 1786 | y | in class |
| `Q8.20` | 28 | `2^-20` | built | 8.5e-05 | 2666 | none | in class, predicted first |
| `Q8.24` | 32 | `2^-24` | built | 4.1e-06 | 3545 | none | in class |
| `Q7.13` | 20 | `2^-13` | built | 0.011 | 1129 | y | exit ticket |
| `Q7.17` | 24 | `2^-17` | built | 0.00069 | 2005 | none | hand-back |
| `Q8.26` | 34 | `2^-26` | built | 2.2e-07 | 3985 | none | hand-back |
| `Q8.28` | 36 | `2^-28` | built | 2.2e-07 | never | none | hand-back |

A sample report, as students receive it ([`handouts/rosen_q8_16.report.txt`](handouts/rosen_q8_16.report.txt)):

```text
build: rosen_q8_16
format: Q8.16 (24 bits, 16 fraction bits)
float check: register x, max_error 0.05
clocks: 4000

result: built
max_error_vs_sel: 0.00138723  (bound 0.05)
max_error_vs_float: {"x": 0.00138723, "y": 0.00282018}
stalled: {"x": 1786, "y": 1788}
growing: y

notes:
note: rosen_q8_16: the gap between 'y' and the float run of the same graph is growing: 0.000394, 0.00134, 0.00276, 0.00282 by quarter of the run (185 LSB of Q8.16 in the last); the error reported holds for a run of this length
note: rosen_q8_16: 'x' stopped changing at clock 1786 of 4000 while the float run of the same graph moved a further 0.00142 (93 LSB of Q8.16): its update is below one LSB; more fraction bits or a larger step would follow it
note: rosen_q8_16: 'y' stopped changing at clock 1788 of 4000 while the float run of the same graph moved a further 0.00288 (189 LSB of Q8.16): its update is below one LSB; more fraction bits or a larger step would follow it
```

---

## 4. Setup

**Instructor machine**

    git clone https://github.com/tjamescouch/sel2rtl && cd sel2rtl
    pip install -e .
    python3 /path/to/lab00_rosenbrock.py lab00_out

The driver takes about ten seconds. It checks every result against pinned values and fails if any has changed. If it fails, update this document before teaching; do not teach from remembered numbers.

**Students** need only the handouts: `rosen.sel`, the `*.report.txt` files, and the figures in [`handouts/`](handouts/) (pre-generated alongside the `*_traces.npz` trace files, or reproduced by the driver and `python courses/replay.py --write`). Hand out reports and reveal figures one at a time, after the prediction for that format has been made.

**Laptop variant (pure `sellab`, no Python):** students can open `sellab` inside this lab directory and replay any block from [`figures.txt`](figures.txt):

```text
sel> :load handouts/rosen.sel
sel> d[t: 0..N-1] = 0
sel> :use handouts
sel> :compare x16 ; rosen(d)
```

With the optional `sellab[rtl]` extra (`sel2rtl` installed), students can also compile and sweep formats live from the prompt:

```text
sel> :fixed rosen(d) Q8.16
sel> :fixed rosen(d) frac=12..28 (9) plot stall(x) ref 919 + 220 (frac - 12)
```

---

## 5. The 90 minutes

### 0 to 10: the unit and the range

Put `Q8.16` on the board. Students compute the LSB (`2^-16`, about `1.53e-5`) and the range (`[-128, 128 - 2^-16]`).

Then list the six in-class formats and ask one question:

> The program contains the constant 40. Which of these words cannot hold it?

`Q6.10` has range `[-32, 32)`. It cannot. Everything with `m >= 7` can.

### 10 to 20: read the source as mathematics

Walk through `rosen.sel`. Students identify:

- the function being minimised and its minimum;
- which names are registers and which are constants;
- the difference between the step size and the update.

Do not explain SEL syntax beyond what is on the page.

### 20 to 35: two refusals, two reasons

Hand out the `Q6.10` report. The build is refused:

    the constant 40.0 in the equations does not fit Q6.10; refusing the build

Then `Q8.8`. Same total width, 16 bits, with the bits moved from fraction to integer. The constant now fits. The build is still refused:

    the fixed-point 'x' drifts 0.289 from the float run of the same graph (bound 0.05); refusing the build

Stay here until someone can say the difference in one sentence:

> The first word cannot represent the program. The second can, but computes something too far from the float answer.

Ask what a designer with a 16-bit budget should conclude. Neither split of 16 bits works for this program.

### 35 to 50: passing is not arriving

Hand out `Q8.12`, then `Q8.16`. Both build. Both are under the 0.05 bound.

Have students find the two kinds of note in the `Q8.16` report:

- **`stalled`:** `x` stopped changing at clock 1786 of 4000, while the float run moved a further 93 LSBs.
- **`growing`:** the gap between `y` and the float run widened in every quarter of the run.

Then ask:

> The build passed. Did the hardware reach the minimum?

It did not. `x` froze at clock 1786, short of where the float run ended. The bound was loose enough to let that pass.

A sentence for students:

> Once the update no longer changes the stored value, the hardware has stopped, whether or not the float run has.

Also point out what `growing` means for the reported error: it holds for a run of this length, and a longer run would report a larger one.

After students read the `Q8.16` report, show the trajectory and gap panels ([`handouts/stall_and_gap.png`](handouts/stall_and_gap.png), generated by [`figures.txt`](figures.txt)) and the valley portrait ([`handouts/valley.png`](handouts/valley.png)):

<img src="handouts/stall_and_gap.png" width="760" alt="Left: x against clock showing Q8.12 freezing near 0.978 while float reaches 1; right: log-scale gap to float showing evenly spaced stall knees at 919, 1786, 2666, and 3545">

<img src="handouts/valley.png" width="760" alt="Left: Rosenbrock valley contours and trajectory from (-1, 1) to (1, 1); right: zoomed view near (1, 1) showing Q8.12 and Q8.16 stopping short on the valley floor">

### 50 to 70: the stall law

Put three measured stall clocks on the board and withhold the fourth:

| Fraction bits | `x` last changes at |
|---:|---:|
| 12 | 919 |
| 16 | 1786 |
| 20 | ? |
| 24 | 3545 |

Students predict the `Q8.20` clock. Then hand out the report: **2666**.

The pattern: each extra fraction bit buys about 220 clocks (867, 880 and 879 clocks per four bits).

Why 220? Near the minimum the slow direction of the descent shrinks by a fixed factor each clock, so the update halves at a fixed interval, and one more bit of resolution is one more halving.

For a numerical-methods audience, derive it:

- Hessian at `(1, 1)`: `[[82, -40], [-40, 20]]`, with eigenvalues about `0.394` and `101.6`.
- The slow mode shrinks by `1 - 0.008 * 0.394 = 0.99685` per clock.
- Halving time: `ln 2 / 0.00315`, about **220 clocks**.

For other audiences, skip the Hessian and let the table carry it.

### 70 to 80: does a wider word cure it?

Students predict from the law:

- `Q8.26`: `3545 + 2 * 220 = 3985`. Just inside the run.
- `Q8.28`: `3545 + 4 * 220 = 4425`. Past the end of the run.

Hand out both reports. `Q8.26` stalls at **3985**. `Q8.28` reports no stall.

Ask whether `Q8.28` has fixed the problem. It has not; the stall has moved past clock 4000. With the run lengthened to 6000 clocks, `Q8.28` stalls at clock **4424** (measured, not part of the handouts).

The conclusion students should reach:

> More fraction bits delay the stall. They do not remove it. Whether that matters depends on how long the hardware runs.

### 80 to 90: exit ticket

Hand out the `Q7.13` report cold. Students answer on paper:

1. Was the build refused or built? Quote the line.
2. Which notes does it carry, and what does each one mean?
3. Without running anything: at which clock would `Q7.14` stall?

Expected: built, error `0.011`; `x` stalled at 1129 and `y` has a growing gap; `Q7.14` at about `1129 + 220 = 1349`. Measured: 1352 (not in the handouts).

---

## 6. What students hand back

One page, using the `Q7.17`, `Q8.26` and `Q8.28` reports.

1. For each format, give the LSB and the signed range.
2. Classify each build using the table in section 1. Quote the report line that supports each classification.
3. The `Q8.26` and `Q8.28` builds report nearly the same error, yet one carries a `stalled` note and the other does not. Explain what the note is telling you that the error is not.
4. A colleague says: "`Q8.28` passes with no notes, so it matches floating point." Write two sentences in reply.

**Grading.** Grade the classification and the reasoning. A student who says the stall moves later with more bits but does not disappear has understood the lab. A student who says a wide enough word makes the error zero has not.

---

## 7. Instructor notes

- **The stall is not exactly "update below one LSB".** In the float run, the `x` update falls below one LSB at clock 1404 for `Q8.16`, yet the register keeps changing until 1786. At the stall clock the float update is about 0.3 LSB, in every format measured. The compiler's note ("its update is below one LSB") is true but not a threshold. I did not trace why the figure is 0.3. Do not tell students that any update under one LSB is lost.
- **`Q8.26` and `Q8.28` report the same error, `2.2e-07`.** I did not investigate why. Do not build an exercise on that number.
- **Two refusal reasons appear here; a third does not.** This program never overflows a register during the run, so students will not see an overflow refusal. The repo's `pend16` build is the example of that.
- **`Q7.13` and `Q7.17` use 7 integer bits** to show that the range, not just the fraction, is a choice. Range `[-64, 64)` holds the constant 40.
- **Bit-exact is a separate claim.** Each build also writes `NAME.v` and `NAME_tb.v`. The slice README describes checking a build in both simulators with `node src/verify_slice.mjs build DIR NAME`. That was not run for this lab. If you say "the simulators agree", run it first.

### Not in this lab

Dropped from the earlier plan to keep one source:

| Topic | Where it lives | Why it is out |
|---|---|---|
| FIR filter, `fir8` | `examples/slice/fir.sel` | A second program. Its lesson (solved constants, stream-tail refusal, tap recovery versus datapath error) deserves its own lab |
| Inverted pendulum, `pend16` | `examples/slice/pend.sel` | A third program. It is the overflow-refusal case |
| `lms4` learner | `examples/slice/learnvec.sel` | A fourth program, and it needs the weights-as-registers idea first |
| XOR demo | sel2rtl README | Its point (a right decision can hide a wrong margin) cannot be seen in the hosted demo |

---

## 8. Checklist

- [ ] The driver runs and prints `all 10 results match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `rosen.sel`, the ten `*.report.txt` files, and the figures in `handouts/`.
- [ ] Reports and figures are revealed one at a time, after each prediction.
- [ ] The `Q8.20` clock is not on any slide before students predict it.
- [ ] The `0.0 * d[t-1]` explanation has been checked.
- [ ] If the simulators are mentioned, `verify_slice.mjs` has been run on these builds.

---

## 9. The driver

Included as [`lab00_rosenbrock.py`](lab00_rosenbrock.py):

```python
"""SEL lab 00 driver: one Rosenbrock program, ten fixed-point formats.

Builds the same recurrence at each format with sel2rtl's slice compiler and
records what the build said: refused (and why), or built, with its measured
error against the float run, any stalled registers, and any growing error.

Writes, into the output folder:
  rosen.sel                the source the students read
  <name>.report.txt        one plain-text report per format (the handout)
  <name>_traces.npz        scaled fixed-point and float traces per built format
                           (index 0 = initial value, length CLOCKS + 1)
  summary.md               the results table

The expected results below are pinned. If the compiler changes them, this
script fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab00_rosenbrock.py [output_dir]
Needs: sel2rtl importable (pip install -e . in a checkout), or run from a
       checkout root so that ./src is found.
"""
import contextlib
import io
import json
import pathlib
import sys

try:
    from sel2rtl import slice as sl
except ImportError:
    sys.path.insert(0, str(pathlib.Path.cwd() / "src"))
    from sel2rtl import slice as sl

ROSEN = """N = 4000

rosen(d) = x
  where x[t: 0..N] = x[t-1] - 0.008 * (0.0 * d[t-1] - 2 * (1 - x[t-1]) - 40 * x[t-1] * (y[t-1] - x[t-1] * x[t-1]))
        y[t: 0..N] = y[t-1] - 0.008 * (0.0 * d[t-1] + 20 * (y[t-1] - x[t-1] * x[t-1]))
        x[0] = -1
        y[0] = 1
"""

CLOCKS = 4000
BOUND = 0.05

# (width, fraction, where it is used in the lab)
FORMATS = [
    (16, 10, "in class"),
    (16, 8, "in class"),
    (20, 12, "in class"),
    (24, 16, "in class"),
    (28, 20, "in class, predicted first"),
    (32, 24, "in class"),
    (20, 13, "exit ticket"),
    (24, 17, "hand-back"),
    (34, 26, "hand-back"),
    (36, 28, "hand-back"),
]

# Pinned results: "refused" with a phrase from the message, or the clock at
# which x last changes (None = x never stalls within the run).
EXPECTED = {
    (16, 10): ("refused", "does not fit"),
    (16, 8): ("refused", "drifts"),
    (20, 12): ("built", 919),
    (24, 16): ("built", 1786),
    (28, 20): ("built", 2666),
    (32, 24): ("built", 3545),
    (20, 13): ("built", 1129),
    (24, 17): ("built", 2005),
    (34, 26): ("built", 3985),
    (36, 28): ("built", None),
}


def qname(w, f):
    return f"Q{w - f}.{f}"


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab00_out")
    out.mkdir(parents=True, exist_ok=True)
    src = out / "rosen.sel"
    src.write_text(ROSEN)
    rows = []
    for w, f, use in FORMATS:
        name = f"rosen_q{w - f}_{f}"
        sc = {"name": name, "function": "rosen", "streams": ["d"],
              "format": {"width": w, "fraction": f},
              "float_check": {"call": "rosen(d)", "register": "x", "max_error": BOUND}}
        lines = [f"build: {name}", f"format: {qname(w, f)} ({w} bits, {f} fraction bits)",
                 f"float check: register x, max_error {BOUND}", f"clocks: {CLOCKS}", ""]
        said = io.StringIO()
        kind, want = EXPECTED[(w, f)]
        try:
            with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
                rep = sl.build(src, sc, out, {"d": [0.0] * CLOCKS})
        except Exception as e:  # a refusal is a result
            msg = str(e)
            lines += ["result: REFUSED", f"message: {msg}"]
            assert kind == "refused" and want in msg, (qname(w, f), msg)
            rows.append((qname(w, f), w, f"2^-{f}", "refused", msg.split(";")[0], "", "", use))
        else:
            st = rep.get("stalled", {})
            growing = sorted(rep.get("error_trend", {}).get("growing", {}))
            x_clock = st.get("x", {}).get("last_change_clock")
            assert kind == "built" and x_clock == want, (qname(w, f), x_clock, want)
            lines += ["result: built",
                      f"max_error_vs_sel: {rep['max_error_vs_sel']:.6g}  (bound {rep['error_bound']})",
                      "max_error_vs_float: " + json.dumps(
                          {k: float(f"{v:.6g}") for k, v in rep["max_error_vs_float"].items()}),
                      "stalled: " + (json.dumps({k: v["last_change_clock"] for k, v in st.items()})
                                     if st else "none"),
                      "growing: " + (", ".join(growing) if growing else "none"), "", "notes:"]
            notes = [ln for ln in said.getvalue().splitlines()
                     if ln.startswith("note:") and "18x18" not in ln]
            lines += notes if notes else ["(none)"]
            rows.append((qname(w, f), w, f"2^-{f}", "built", f"{rep['max_error_vs_sel']:.2g}",
                         str(x_clock) if x_clock is not None else "never",
                         ", ".join(growing) if growing else "none", use))
        (out / f"{name}.report.txt").write_text("\n".join(lines) + "\n")
        print(f"{qname(w, f):7s} {rows[-1][3]:8s} {rows[-1][4]}")

    table = ["| Format | Bits | LSB | Build | Error vs float in `x`, or refusal | `x` last changes at clock | Growing gap | Used |",
             "|---|---:|---:|---|---|---:|---|---|"]
    for q, w, lsb, res, detail, clock, growing, use in rows:
        table.append(f"| `{q}` | {w} | `{lsb}` | {res} | {detail} | {clock} | {growing} | {use} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} results match the pinned values; reports in {out}/")


if __name__ == "__main__":
    main()
```
