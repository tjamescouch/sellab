# SEL lab 02: the registers all fit

## A balanced pendulum, a shove, and the number computed on the way

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in numerical methods, DSP, control, or hardware for ML.
**Prerequisites:** [Lab 00](../lab00-rosenbrock/README.md) and [Lab 01](../lab01-fir8/README.md) (formats, refusals, error in LSBs). Students can read a state-feedback law. No Verilog.
**Tested against:** sel2rtl `2b8e020` (package version 0.5.3), run from a checkout; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24. The simulators (Icarus, owaveform) were not run.

---

## 1. The claim

A word can hold every register of a design and still be too small for it, because the hardware has to compute values it never stores. And a build is judged on the stream it was shown: the same 16-bit pendulum passes a gentle shove and is refused a hard one.

Students see this with **one source program** built fourteen times. Between builds the word format and the size of the shove change; in the last two, one line of the source does (the angle the pendulum is released from).

### What the build can say

| What happened | What the build says | Where students see it |
|---|---|---|
| It fits and is close enough | Built, with the error under the bound | `Q6.10` unshoved and at shoves of 10 and 14 |
| A value computed on the way to a register did not fit | Refused, naming a register and its drift. It does **not** name the value | `Q6.10` at shoves of 15 and 20; `Q7.10` at 40; `Q8.10` at 60 |
| More fraction bits, same integer bits | Refused, with the same drift | `Q6.12` at a shove of 20 |
| One more integer bit | Built | `Q7.10` at a shove of 20 |

The second row is the point of the lab. The refusal reports a symptom. Finding the cause is the students' work.

### Teaching objective in one sentence

Students should leave able to size the integer part of a word from the largest value the arithmetic produces, not from the registers, and to say what stream a passing build was passed on.

---

## 2. The source

An inverted pendulum held upright by a gain that sel solves, with the controller and the pendulum itself both on the chip. Included in [`handouts/pend.sel`](handouts/pend.sel) (the driver also writes it for you).

```math
\begin{aligned}
\mathrm{care}&=\arg\min_{l_1,\,l_2,\,l_3\,\in\,\mathbb R}\ \mathrm{mean}_{ij}\Big(A^\top P+P A-\frac{(PB)(B^\top P)}{r}+Q\Big)_{ij}^2,\qquad P=\begin{pmatrix}l_1^2&l_1l_2\\ l_1l_2&l_2^2+l_3^2\end{pmatrix} \\
\mathit{th}_t&=\mathit{th}_{t-1}+\tfrac1{32}\,\mathit{om}_{t-1},\qquad \mathit{th}_0=0.6 \\
\mathit{om}_t&=\mathit{om}_{t-1}+\tfrac1{32}\big(9.81\sin\mathit{th}_{t-1}-0.2\,\mathit{om}_{t-1}+d_{t-1}+\mathrm{relu}(16-s_{t-1})-\mathrm{relu}(-16-s_{t-1})-16\big),\qquad \mathit{om}_0=0 \\
u_t&=0\,u_{t-1}+\mathrm{relu}(16-s_{t-1})-\mathrm{relu}(-16-s_{t-1})-16,\qquad u_0=0 \\
\text{with}\quad s_t&=\frac{l_1l_2}{r}\,\mathit{th}_t+\frac{l_2^2+l_3^2}{r}\,\mathit{om}_t
\end{aligned}
```

```sel
T = 384
r = 0.5

A  = [[0, 1], [9.81, -0.2]]
At = [[0, 9.81], [1, -0.2]]
B  = [[0], [1]]
Bt = [[0, 1]]
Q  = [[10, 0], [0, 1]]

care = @[l1: R, l2: R, l3: R]
  mean((At P + P A - (P B) (Bt P) / r + Q)^2)
  where P = [[l1 * l1, l1 * l2], [l1 * l2, l2 * l2 + l3 * l3]]
care via lbfgs >> newton start l1: 20.0 start l2: 5.0 start l3: 2.5

pend(d, l1, l2, l3) = th
  where th[t: 0..T] = th[t-1] + om[t-1] / 32
        om[t: 0..T] = om[t-1] + (9.81 * sin(th[t-1]) - 0.2 * om[t-1] + d[t-1] + relu(16 - l1 * l2 / r * th[t-1] - (l2 * l2 + l3 * l3) / r * om[t-1]) - relu(0 - 16 - l1 * l2 / r * th[t-1] - (l2 * l2 + l3 * l3) / r * om[t-1]) - 16) / 32
        u[t: 0..T] = 0.0 * u[t-1] + relu(16 - l1 * l2 / r * th[t-1] - (l2 * l2 + l3 * l3) / r * om[t-1]) - relu(0 - 16 - l1 * l2 / r * th[t-1] - (l2 * l2 + l3 * l3) / r * om[t-1]) - 16
        th[0] = 0.6
        om[0] = 0
        u[0] = 0
```

```math
\begin{aligned}
&A^{\mathsf T}P+PA-\tfrac{1}{r}\,PBB^{\mathsf T}P+Q=0,\qquad P=LL^{\mathsf T},\qquad K=\tfrac{1}{r}B^{\mathsf T}P=\tfrac{1}{r}\big[\,l_1l_2,\ \ l_2^2+l_3^2\,\big]\\[4pt]
&v_t=K_1\theta_{t-1}+K_2\,\omega_{t-1},\qquad
u_t=\mathrm{relu}(16-v_t)-\mathrm{relu}(-16-v_t)-16\\[4pt]
&\theta_t=\theta_{t-1}+\tfrac{1}{32}\,\omega_{t-1},\qquad
\omega_t=\omega_{t-1}+\tfrac{1}{32}\big(9.81\sin\theta_{t-1}-0.2\,\omega_{t-1}+d_{t-1}+u_t\big)
\end{aligned}
```

Things to know before class:

- **The gain is solved, not typed.** `care` is the Riccati equation as a selection. sel finds `l1 = 6.0350`, `l2 = 1.7060`, `l3 = 0.5261`, which gives `K = [20.5913, 6.3744]`. The compiler folds those into the datapath as constants.
- **Three registers:** the angle from upright `th`, the angular velocity `om`, and the torque the controller asks for, `u`.
- **The long expression is a clip.** `relu(16 - v) - relu(-16 - v) - 16` is `-v` limited to `[-16, 16]`: the actuator cannot push harder than 16. Have a student check the three cases on the board.
- **`d` is a disturbance torque.** It is zero except for eight clocks starting at clock 256, when the pendulum is shoved. The size of the shove is the thing that changes between builds.
- **The pendulum is released at 0.6 rad**, about 34 degrees from upright, and the run is 385 clocks of 1/32 s.
- **The plant is the nonlinear one,** `sin(th)` and all. The gain was designed on the linearisation about upright.

---

## 3. Formats

Convention as before: `Qm.n` has `m` integer bits including the sign; the range is `[-2^(m-1), 2^(m-1))`.

### Measured results

Produced by the driver in section 9. The float check is on register `th` with `max_error = 0.3`. The sixth column is not from any build: it is read off the floating-point run, and section 5 says what it is.

| Build | Bits | Range | Result | Error vs float in `th`, or refusal | Largest value before the clip (float run) | Used |
|---|---:|---|---|---|---:|---|
| `Q6.10`, no shove | 16 | `[-32, 32)` | built | 0.0039 | 28.35 | in class |
| `Q6.10`, shove 10 | 16 | `[-32, 32)` | built | 0.0043 | 28.35 | in class |
| `Q6.10`, shove 20 | 16 | `[-32, 32)` | refused | the fixed-point 'th' drifts 1.16 from the float run of the same graph (bound 0.3) | 39.83 | in class |
| `Q6.12`, shove 20 | 18 | `[-32, 32)` | refused | the fixed-point 'th' drifts 1.16 from the float run of the same graph (bound 0.3) | 39.83 | in class |
| `Q7.10`, shove 20 | 17 | `[-64, 64)` | built | 0.0039 | 39.83 | in class |
| `Q6.10`, shove 14 | 16 | `[-32, 32)` | built | 0.0040 | 31.65 | in class |
| `Q6.10`, shove 15 | 16 | `[-32, 32)` | refused | the fixed-point 'th' drifts 1.15 from the float run of the same graph (bound 0.3) | 32.77 | in class |
| `Q7.10`, shove 30 | 17 | `[-64, 64)` | built | 0.0050 | 63.89 | in class, predicted first |
| `Q7.10`, shove 40 | 17 | `[-64, 64)` | refused | the fixed-point 'th' drifts 1.57 from the float run of the same graph (bound 0.3) | 99.34 | in class |
| `Q8.10`, shove 50 | 18 | `[-128, 128)` | built | 0.0074 | 127.81 | exit ticket |
| `Q8.10`, shove 60 | 18 | `[-128, 128)` | refused | the fixed-point 'th' drifts 27.6 from the float run of the same graph (bound 0.3) | 154.20 | hand-back |
| `Q11.13`, shove 60 | 24 | `[-1024, 1024)` | built | 0.0047 | 154.20 | hand-back |
| `Q6.10`, no shove, released at 0.77 | 16 | `[-32, 32)` | built | 0.0044 | 31.86 | hand-back |
| `Q6.10`, no shove, released at 0.78 | 16 | `[-32, 32)` | refused | the fixed-point 'th' drifts 1.16 from the float run of the same graph (bound 0.3) | 32.06 | hand-back |

In every row, the build passed exactly when the sixth column is inside the range in the third. The driver asserts this for all fourteen.

A refusal, as students receive it ([`handouts/pend_q6_10_s20.report.txt`](handouts/pend_q6_10_s20.report.txt)):

```text
build: pend_q6_10_s20
format: Q6.10 (16 bits, 10 fraction bits)
float check: register th, max_error 0.3
released at 0.6 rad; shoved with torque 20 for clocks 256 to 263
clocks: 385

result: REFUSED
message: the fixed-point 'th' drifts 1.16 from the float run of the same graph (bound 0.3); refusing the build
```

---

## 4. Setup

**Instructor machine**

    git clone https://github.com/tjamescouch/sel2rtl && cd sel2rtl
    pip install -e .
    python3 /path/to/lab02_pendulum.py lab02_out

The driver takes under ten seconds. It checks every result against pinned values, checks its own floating-point run of the loop against the compiler's on every passing build, and checks the rule above on every build. It fails if any of these has changed. If it fails, update this document before teaching.

**Students** need only the handouts: `pend.sel`, the fourteen `*.report.txt` files, and the figures in [`handouts/`](handouts/). Hand out reports and reveal figures one at a time, after the prediction for that build has been made.

**Laptop variant (pure `sellab`):** students can open `sellab` inside this lab directory and replay any block from [`figures.txt`](figures.txt). The Riccati solve runs on their machine, and the value before the clip is one line they can type:

```text
sel> :load handouts/pend.sel
sel> care
sel> :data l1=care.l1
sel> :data l2=care.l2
sel> :data l3=care.l3
sel> a20 = npz("pend_runs.npz", "fth20")
sel> b20 = npz("pend_runs.npz", "fom20")
sel> pre20[t: 0..T+1] = 0 - 16 - l1 l2 / r * a20[t] - (l2 l2 + l3 l3) / r * b20[t]
```

[`handouts/pend_runs.npz`](handouts/pend_runs.npz) holds the floating-point runs for shoves of 10, 20 and 30 (`fth`, `fom`, `fu` followed by the shove), the `Q7.10` build under a shove of 20 (`bth20`, `bu20`), and the 16-bit run that was refused (`wth20`, `wu20`). Each has 386 entries: the starting value, then one a clock.

---

## 5. The 90 minutes

### 0 to 10: read the source as mathematics

Walk through `pend.sel`. Students identify:

- what is solved (three numbers, which make two gains) and what is given;
- the three registers;
- where the actuator's limit of 16 is, and that the long expression is a clip.

### 10 to 20: size the word from the registers

Ask the class to choose the integer bits. The reasoning students give:

- the angle starts at 0.6 rad and should fall to zero;
- the velocity is a few radians a second;
- the torque is clipped to `[-16, 16]`.

So `Q6`, which holds `[-32, 32)`, has twice the room the largest register needs. Write that argument on the board and leave it there.

Hand out `Q6.10` with no shove, then with a shove of 10. Both build, with errors of `0.0039` and `0.0043` rad.

### 20 to 35: a harder shove

Hand out `Q6.10` with a shove of 20:

    the fixed-point 'th' drifts 1.16 from the float run of the same graph (bound 0.3); refusing the build

Ask which earlier lab this resembles. No constant is out of range, and the stream fits (20 is inside `[-32, 32)`). It is a drift, and in Labs 00 and 01 a drift was cured by fraction bits. Students predict `Q6.12`.

Hand it out: refused, and the drift is still `1.16`. Four times the resolution changed nothing in the third figure.

Stay here until someone says it:

> If more precision does not change the error at all, the error was never one of precision.

### 35 to 50: one more integer bit

Hand out `Q7.10` with the same shove. Built, error `0.0039`, the same as with no shove at all.

So something needed to be larger than 32. Ask what. Students will look for a register, and there is none: in the `Q7.10` build the angle never passes `0.68` rad, the velocity `2.6`, and the torque is `16` at most.

Send them back to the source. The clip is applied to a number, and that number has to be computed first:

```math
-16-K_1\theta-K_2\,\omega
```

Have them evaluate it by pencil at the moment of release, with `K_1 = 20.59`, `th = 0.6`, `om = 0`: it is `-28.35`. The design was within 3.65 of the end of the word before anything had been shoved.

Then show [`handouts/before_the_clip.png`](handouts/before_the_clip.png):

<img src="handouts/before_the_clip.png" width="760" alt="Left: the value before the clip against clock for shoves of 10, 20 and 30 in the floating-point run, with horizontal lines at minus 32 and minus 64; the shove of 10 stays above minus 32, the shove of 20 dips to about minus 40, the shove of 30 touches just above minus 64. Right: the same value from the release, starting at about minus 28 and rising to minus 16">

A sentence for students:

> The registers say what must be stored. The word must also hold everything computed on the way there.

### 50 to 65: the float run tells you before you build

Give the class the sixth column of the table in section 3 for the shoves they have not seen, and nothing else:

| Shove | Largest value before the clip, float run |
|---:|---:|
| 14 | 31.65 |
| 15 | 32.77 |
| 30 | 63.89 |
| 40 | 99.34 |

Students predict four builds: `Q6.10` at 14 and at 15, `Q7.10` at 30 and at 40. Then hand out the reports: built, refused, built, refused.

The `Q7.10` build at a shove of 30 is the one to dwell on. It passed with `0.11` to spare in a range of 64. Ask whether anyone would ship it.

### 65 to 80: what the refused chip would have done

The compiler refused the 16-bit build, so there is no hardware. But its integer model of that word can still be run, and [`handouts/shoved.png`](handouts/shoved.png) shows it against the float run and the 17-bit build:

<img src="handouts/shoved.png" width="760" alt="Left: the angle after the shove; the float run and the Q7.10 build rise to about 0.68 rad and return to zero, while the refused Q6.10 run climbs to about 1.1 rad and stays there. Right: the torque asked for; float and Q7.10 fall to minus 16 and hold there, while the Q6.10 run jumps to plus 16 at clock 262 and then ranges between about 17 and 32">

Read the right-hand panel with the class, clock by clock:

- up to clock 261 all three agree: the controller pushes back harder each clock, `-3.97`, `-7.54`, `-10.74`, `-13.60`;
- at clock 262 the float run reaches the actuator's limit, `-16.00`. The 16-bit run asks for `+16.16`;
- from clock 265 on it asks for between about 17 and 32, on the wrong side, and up to twice what the actuator can give.

In the float run the value before the clip first leaves `[-32, 32)` at clock 261, where it is `-32.17`. The 16-bit run's torque is first wrong on the next clock.

The pendulum ends the run `1.15` rad from upright, and stays there. The drift the refusal reported, `1.16`, is the largest gap between that run's angle and the float run's.

Ask:

> The clip was there so that the controller could never ask for more than 16. Why did it not help?

Because the wrap happened in the number being clipped, before the clip saw it.

### 80 to 90: exit ticket

Students answer on paper, with only this line in front of them: *under a shove of 50, the largest value before the clip in the float run is 127.81.*

1. Which is the narrowest integer part that should build?
2. The team's test stream has a shove of 50 and that build passes. What exactly has been shown?

Then hand out the `Q8.10` report at a shove of 50.

Expected: `Q8`, which holds `[-128, 128)`; measured, built with an error of `0.0074`. For the second question: that this word holds this design under this shove, with `0.19` to spare, and nothing about a shove of 51.

---

## 6. What students hand back

One page, using four reports: `Q8.10` and `Q11.13` at a shove of 60, and `Q6.10` released at `0.77` and at `0.78` rad with no shove. The last two were built from [`handouts/pend_a77.sel`](handouts/pend_a77.sel) and [`handouts/pend_a78.sel`](handouts/pend_a78.sel), which differ from `pend.sel` in one line.

1. Classify each build using the table in section 1. Quote the report line that supports each classification.
2. With no shove, the value before the clip is largest at the moment of release. By pencil, find the largest release angle a `Q6` word can take. Say whether the two `Q6.10` reports agree with you.
3. Under a shove of 60 the largest value before the clip is `154.20`. How many integer bits does that need? Say whether the two reports at a shove of 60 agree with you.
4. A colleague says: "The 16-bit build passed every test stream we had, so 16 bits is enough." Write two sentences in reply.

**Grading.** For question 2 the answer is `(32 - 16) / 20.59 = 0.777` rad: `0.77` builds and `0.78` is refused. For question 3, nine bits: `Q8` is refused and `Q11` builds. Grade the reasoning in questions 1 and 4. A student who says that a pass is a statement about the streams that were tried, and that the integer part must be sized from the arithmetic and not from the registers, has understood the lab. A student who sizes the word from the registers' ranges has not.

---

## 7. Instructor notes

- **The refusal does not say what overflowed, and neither did I read it out of the compiler.** The cause given in this lab rests on three things the driver checks: the rule (built exactly when the float run's value before the clip fits the word) holds on all fourteen builds; more fraction bits leave the drift unchanged; and the 16-bit run's torque first goes wrong on the clock after that value first leaves the word. I did not instrument the datapath's intermediate wires. The wrong torque at clock 262, `+16.16`, is what two wraps of a 6-bit integer part would give (`-32.17` becomes `+31.83`, and `-31.83 - 16` becomes `+16.17`), which I worked by hand and did not check against the generated arithmetic.
- **The 16-bit run in the figure is the compiler's integer reference, not a simulation of Verilog.** A refused build writes no Verilog. The driver asserts that the largest gap between that run's angle and the float run's is the `1.16` in the refusal, so it is the run that was refused.
- **The rule is close to the edge twice.** `63.89` against 64 and `127.81` against 128 passed. The value in the fixed-point run is not exactly the float run's, so a design this close could go either way; the rule is a guide for sizing, and these two builds are not evidence that the margin can be zero. While preparing the lab I also built nine shoves from 0 to 60 at `Q6.10`, `Q7.10` and `Q8.10`; all 27 obeyed the rule. That sweep is not in the driver.
- **Other values are computed on the way too.** The sum inside the velocity update is one. In these builds the value before the clip was always the largest, which is why one column predicts every row. I did not check that for other gains or other plants.
- **Every passing report carries `stalled` notes.** Here they are benign: the pendulum has settled, and the float run moves only a few LSBs further. Say so once, so that students who learned in Lab 00 to distrust a stall do not chase it.
- **Above a shove of 60 the lab stops.** At `Q11.13` a shove of 80 was refused for a drift in `u` that I did not investigate, and at 60 the pendulum swings past 5 rad before it returns. Neither is used.
- **sel2rtl's own example for this design reports that its no-overflow proof does not close** (its intervals never do, the example says). That was not run here. It is consistent with this lab: for this design, how much room is needed depends on how hard it is pushed.
- **Bit-exact is a separate claim.** Checking a build in the simulators was not done for this lab.

---

## 8. Checklist

- [ ] The driver runs and prints `all 14 results match the pinned values, the driver's float run equals every passing build's, and every build obeys the rule`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `pend.sel`, the fourteen `*.report.txt` files, and the figures in `handouts/`.
- [ ] The argument for `Q6` from the registers is on the board before the shove of 20 is handed out.
- [ ] The sixth column of the results table is not shown before minute 50.
- [ ] `before_the_clip.png` is not shown before students have looked for a register and failed to find one.
- [ ] If the simulators are mentioned, they have been run on these builds.

---

## 9. The driver

[`lab02_pendulum.py`](lab02_pendulum.py). It writes the source (and the two one-line variants), one report per build, one trace file per passing build and `pend_runs.npz` into the folder it is given, along with the Verilog and JSON the compiler produces and a `summary.md` holding the table of section 3. Only the sources, reports, traces and `pend_runs.npz` are kept in [`handouts/`](handouts/).
