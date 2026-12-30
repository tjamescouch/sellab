# Circuits and control, lab 01: a gate that bounces, a trigger that remembers, and a solve that got the history wrong

## A stationary point of the residual is not a solution of the equation

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in electrical engineering, control or applied mathematics.
**Prerequisites:** [lab 00](../lab00-tunnel/README.md). First-order differential equations; what a logic threshold is.
**Tested against:** sel at commit `b264961` (its main branch) and at `49f054a` (a working checkout), with identical output on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

Lab 00's circuit had two states and remembered which it was in. This lab puts that memory in a waveform. A whole output waveform can be found as one selection: the function that leaves the least residual in the circuit's differential equation. For a circuit with memory that landscape has more than one valley, one for each history of switching, and only one of them has its floor at zero. A solver can stop at the bottom of another, with a gradient of `5e-15` and a waveform the circuit could never produce. The value of the objective tells you which valley you are in, because for a residual you know what the right floor is.

Students see this with **one program** that solves a plain gate and a Schmitt trigger on the same noisy ramp.

### Three solves

| Solve | Residual | Largest gap to the integrated equation | Highest output | What sel says |
|---|---:|---:|---:|---|
| the plain gate | 5.9e-05 | 0.00 V | 3.30 V | converged, certified |
| the trigger, from the default start | 0.43 | 4.37 V | 4.37 V | NOT converged |
| the trigger, started from the plain gate's answer | 2.6e-05 | 0.01 V | 3.30 V | converged, certified |

The supply is 3.3 V. The cold solve's waveform reaches 4.37 V, and its residual is 17,000 times the staged solve's.

### Teaching objective in one sentence

Students should leave able to tell a solved waveform from a stuck one by its residual and its report, and to explain why a circuit with memory needs a start that already has the right history.

---

## 2. The source

Included in [`handouts/schmitt.sel`](handouts/schmitt.sel). It is `schmitt.sel` from sel's gallery, unchanged; its last three lines draw the gallery's picture and play no part here.

```math
\begin{aligned}
\mathrm{plain}&=\arg\min_{h}\ \mathrm{gate\_res}(h,\,0),\qquad \mathrm{schmitt}=\arg\min_{h}\ \mathrm{gate\_res}(h,\,\beta_s) \\
\mathrm{gate\_res}(h,\beta)&=\int_0^1\big(\tau\,v'(t)+v(t)-\mathrm{target}(t)\big)^2\,dt,\qquad v(t)=V_{dd}+t\,h(t) \\
\mathrm{target}(t)&=\tfrac12V_{dd}\Big(1+\tanh\big(G\,(v_{\mathrm{plus}}(t)-v_{\mathrm{in}}(t))\big)\Big),\qquad v_{\mathrm{plus}}(t)=(1-\beta)\,V_{\mathrm{ref}}+\beta\,v(t)
\end{aligned}
```

```sel
Vdd    = 3.3
Vref   = 1.65
G      = 9.0
tau    = 0.014
beta_s = 0.22

ramp(t)  = 0.25 + 2.8 * (1.0 - sqrt((2.0 * t - 1.0)^2 + 0.004))
noise(t) = 0.14 * sin(2.0 * pi * 15.0 * t) + 0.09 * sin(2.0 * pi * 23.0 * t + 0.7)
vin(t)   = ramp(t) + noise(t)

gate_res(h, beta) =
  int[t: 0.0..1.0] (tau * vp(t) + v(t) - target(t))^2
  where v(t)      = Vdd + t * h(t)
        vp(t)     = '[t] v(t)
        vplus(t)  = (1.0 - beta) * Vref + beta * v(t)
        target(t) = Vdd * 0.5 * (1.0 + tanh(G * (vplus(t) - vin(t))))

plain   = @[h: R -> R] gate_res(h, 0.0)
schmitt = @[h: R -> R] gate_res(h, beta_s)

plain   via lbfgs(1500) >> newton disc h: cheb(256) quad 640
schmitt via lbfgs(1500) >> newton disc h: cheb(256) quad 640

-- xaxis: cycle t
picture[i: 0..600] = Vdd + i / 600 * plain(i / 600)
picture_x[i: 0..600] = i / 600
```

```math
\begin{aligned}
\text{gate}(\beta)&=\arg\min_{v}\ \int_0^1\Big(\tau\,\dot v+v-V_{dd}\,\sigma\big(G\,(v_+-v_{\mathrm{in}})\big)\Big)^2dt,\qquad v(0)=V_{dd}\\
v_+&=(1-\beta)\,V_{\mathrm{ref}}+\beta\,v,\qquad \sigma(x)=\tfrac12(1+\tanh x)
\end{aligned}
```

Things to know before class:

- **`vin` is a slow triangle ramp with two sine waves of noise on it.** It rises through the threshold and falls back through it, slowly enough that the noise crosses the threshold several times each way.
- **Both gates are inverters with a lag `tau`.** The output heads for the supply `Vdd` when the input is below the threshold `vplus` and for zero when it is above.
- **For the plain gate `beta = 0`,** and the threshold is fixed at `Vref`, 1.65 V.
- **For the Schmitt trigger `beta = 0.22`,** and the threshold moves with the gate's own output: 2.01 V when the output is high, 1.29 V when it is low. That is positive feedback.
- **The unknown is a function `h`,** with the output written `v(t) = Vdd + t h(t)` so that it starts at the supply whatever `h` is.
- **The objective is the residual of the gate's equation,** squared and integrated over the cycle. A waveform that obeys the equation makes it zero.
- **`disc h: cheb(256) quad 640`** represents `h` by a polynomial of 256 terms.

---

## 3. Measured results

Produced by the driver in section 9. "The integrated equation" is the same differential equation stepped forward in numpy from `v = Vdd` (fourth-order Runge-Kutta, 200,000 steps). "Excess travel" is the total distance the output moves during an edge less its net change: zero for a clean edge.

| Solve | Residual | Largest gap to the integration (V) | Mid-rail crossings | Highest voltage (V) | Excess travel, falling edge (V) | rising edge (V) | Says |
|---|---:|---:|---:|---:|---:|---:|---|
| plain | 5.9e-05 | 0.00 | 2 | 3.30 | 2.0 | 2.3 | converged, certified |
| schmitt, cold | 0.43 | 4.37 | 4 | 4.37 | 0.0 | 9.0 | NOT converged |
| schmitt, staged | 2.6e-05 | 0.01 | 2 | 3.30 | 0.0 | 0.0 | converged, certified |

The plain gate first crosses mid-rail at `t = 0.2685` and last at `0.7675`. The staged trigger crosses at `0.2885` and `0.7845`, when the input is at 1.89 V and 1.38 V.

What sel prints for the cold solve ([`handouts/schmitt_cold.witness.txt`](handouts/schmitt_cold.witness.txt)):

```text
argmin schmitt: objective 0.43422 via lbfgs(1500) >> newton
  NOT converged in 4 iterations, gradient norm 5.09e-15
  h = <function variable h: Chebyshev degree 255 on [0, 1]>
  note: local search; convexity is not checked, so this may be a local optimum; the integral is under-resolved: the objective is 0.43422 with the current quadrature but 0.434214 with twice the points -- raise it with quad N in the strategy; equation residual over t: 0..1: RMS 0.66 against terms of size 3.3 -- NOT satisfied (best fit only)
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab01_schmitt.py lab01_out

The driver takes about 20 seconds. It checks the three solves against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `schmitt.sel`, the three `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** students can run the plain gate and the cold trigger; each takes a few seconds.

```text
sel> :load handouts/schmitt.sel
sel> plain
sel> schmitt
```

The staged solve is started by the driver through sel's Python interface (`run("schmitt", start={"h": ...})`); I did not find a way to do it from the `sellab` prompt.

[`handouts/schmitt_runs.npz`](handouts/schmitt_runs.npz) holds what the figures draw: the time axis `t`, the input `vin`, the three solved waveforms, and the two integrated ones (`true_plain`, `true_schmitt`). The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: a gate on a slow edge

Show [`handouts/bounce.png`](handouts/bounce.png) with the trigger's curve covered if you can:

<img src="handouts/bounce.png" width="760" alt="Left: over one cycle, the input rises raggedly from 0.3 to 3 volts and falls back. The plain gate's output falls from 3.3, bounces back up to 3.0, then falls to zero; on the way back it rises to 1.5, drops to 0.4, then rises to 3.3. The Schmitt trigger's output falls once and rises once, a little later each time. Right: the first edge close up. The input wobbles around 1.7 to 1.9 volts. The plain gate dips to 2.0, recovers to 2.95, then falls. The trigger falls once, cleanly, about 0.02 later">

The input is slow and noisy. The plain gate's output starts down, comes most of the way back, and goes down again. Ask why. The input crossed 1.65 V, then the noise carried it back below, then it crossed again.

Give the measurement: 2.0 V of excess travel on the falling edge and 2.3 V on the rising one. A counter clocked by this output would count extra edges.

### 15 to 30: the trigger

Uncover the trigger. One clean edge each way, 0.0 V of excess travel, and each a little later than the plain gate's: `0.2885` against `0.2685`, `0.7845` against `0.7675`.

Students read the source and find what differs: `beta`. Have them compute the threshold with the output high (2.01 V) and low (1.29 V).

Ask them to connect this to lab 00. Once the output starts to fall, the threshold falls with it, so the input is now well above the threshold and the noise cannot bring it back. The circuit has two states and a band of input voltages, 1.29 to 2.01 V, in which its state depends on where it has been.

### 30 to 50: the solve that got it wrong

Tell students the trigger's waveform in that figure was not the first one obtained. Show the left panel of [`handouts/wrong_history.png`](handouts/wrong_history.png):

<img src="handouts/wrong_history.png" width="760" alt="Left: the trigger solved from the default start, against the integrated equation, dashed. The two agree through the falling edge. Near time 0.6 the solved curve leaves zero, shoots to 4.4 volts, drops to 1.7, rises to 2.8, drops to 1.0 and finally rises to 3.3, while the dashed curve stays at zero until 0.77 and rises once. Right: the trigger started from the plain gate's answer lies on the dashed curve throughout">

Ask what is wrong with it, without the dashed curve. It exceeds the supply, 4.37 V from a 3.3 V gate. It leaves zero at 0.6, long before the input has come back down.

Then read the report. `NOT converged`. And: `gradient norm 5.09e-15`.

Ask:

> The gradient is zero to fifteen places. Why does sel say NOT converged?

Read the note: "equation residual … RMS 0.66 against terms of size 3.3 -- NOT satisfied (best fit only)". The solver is at the bottom of a valley. The floor of that valley is at 0.43. The objective is a residual, and a waveform that obeys the equation would make it zero.

A sentence for students:

> At the bottom of the wrong valley the gradient is zero and the equation is not satisfied.

### 50 to 65: why there is a wrong valley

Ask why the plain gate, solved the same way from the same default start, has no such trouble.

Lead to memory. For the plain gate the target at each moment depends only on the input at that moment; there is one consistent waveform and the residual has one valley. For the trigger the target depends on the output itself. A waveform that switches back early makes its own threshold move, which partly justifies having switched. Each plausible history of switching is a valley; only the true history reaches zero.

Then the fix: start the trigger from the plain gate's answer, which already switches at about the right times. Right panel of `wrong_history.png`: residual `2.6e-05`, within 0.01 V of the integrated equation everywhere.

Ask what the staged start supplied. The history. It is the same idea as lab 00's sweep, where each solve started from the last answer.

### 65 to 80: how would you know without the dashed curve?

List with the class what flagged the cold solve, in the order they could have been noticed:

1. sel's report: `NOT converged`, with the reason.
2. The objective: 0.43 where 0.00003 is attainable, and where zero is the known target.
3. The waveform: above the supply rail.
4. The comparison with an independent integration.

Ask which of these are available for a problem with no independent integrator. The first three. Ask which would still be available if the objective were not a residual, as in lab 00's co-content. Only the report and the picture: there the floor's height was not known in advance.

### 80 to 90: exit ticket

Students answer on paper:

1. A waveform solve reports a gradient of `1e-14` and an objective of 0.4. What do you check next?
2. Why does the Schmitt trigger's residual landscape have several valleys and the plain gate's one?
3. You must solve a new bistable circuit's waveform. What do you start it from?

Expected: what the objective would be for a true solution (zero, for a residual), and what the report's note says. Because the trigger's target depends on its own output. From the solution of a memoryless version of the circuit, or from a solve at a nearby setting.

---

## 6. What students hand back

One page, using the table in section 3 and both figures.

1. For each of the three solves, state what its report claims and whether the table supports it.
2. Explain the plain gate's 2.0 V of excess travel on the falling edge using the close-up panel.
3. The cold solve's falling edge agrees with the integration and its rising edge does not. Suggest why the trouble is at the second edge.
4. A colleague proposes fixing the cold solve by raising `cheb(256)` to `cheb(512)`. Say what the report's note suggests, and what you would try first.

**Grading.** For question 3, credit any argument from history: the waveform is pinned at its start, so the first edge has the right history behind it and the second depends on the first. I did not test this. For question 4: the note mentions an under-resolved integral, but the two quadrature values it quotes differ only in the sixth figure, so resolution is not the problem; sel's gallery reports that this solve sits in the same wrong valley at every resolution it tried. Staging is the first thing to try. A student who accepts the cold waveform because the gradient is zero has missed the lab.

---

## 7. Instructor notes

- **The staged trigger's mid-rail crossings come with the input at 1.89 V and 1.38 V,** not at the thresholds 2.01 V and 1.29 V. Those thresholds hold with the output at a rail; by mid-rail the threshold has itself moved to 1.65 V, and the output lags by `tau`. The driver pins the two measured values and does not test them against a formula.
- **"One valley per switching history" is the gallery's account** of this failure, and fits what was measured: one cold solve that is stationary and wrong, one staged solve that is right. I did not map the valleys or try other starts.
- **The claim about higher resolution in question 4 is the gallery's,** not something this driver ran.
- **The integration is checked against itself:** the driver asserts that halving the number of steps changes the trigger's waveform by less than `1e-6` V.
- **The plain gate's "0.00 V" gap is 0.005 V** before rounding, and the staged trigger's "0.01" is 0.015.
- **The cold solve's numbers are those of a failed search** and are the least likely in this lab to survive a change in sel. If the driver fails only on that row, look at whether the new result is still a wrong valley before rewriting the session around it.
- **The `-- xaxis` line in the source is a drawing directive** for sel's gallery.

---

## 8. Checklist

- [ ] The driver runs and prints `all 3 solves match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `schmitt.sel`, the three `*.witness.txt` files, and the figures in `handouts/`.
- [ ] The left panel of `wrong_history.png` is shown before the right, and before its report.

---

## 9. The driver

[`lab01_schmitt.py`](lab01_schmitt.py). It needs only sel (which comes with sellab) and numpy, and reads `handouts/schmitt.sel`. It writes one file per solve holding what sel printed, and `schmitt_runs.npz`, into the folder it is given, along with a `summary.md` holding the table of section 3.
