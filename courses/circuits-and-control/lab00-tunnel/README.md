# Circuits and control, lab 00: two operating points, and which one you get

## The solver chooses by where it starts; the circuit chooses by where it has been

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in electrical engineering, control or applied mathematics.
**Prerequisites:** [Selections and Solvers, lab 00](../../selections-and-solvers/lab00-wells/README.md). Ohm's law and load lines.
**Tested against:** sel at commit `b264961` (its main branch) and at `49f054a` (a working checkout), with identical output on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

A circuit's operating point is a minimum of a function of its voltages. When that function has two valleys, the circuit has two operating points, and three different rules pick between them: a solver goes to the valley its starting value drains into; the physical circuit stays in the valley it was already in; and "the minimum" as a mathematician would mean it is the deeper one. These rules disagree. The landscape shows all three, and it shows the failure: a valley that fills in as a setting changes, at which point the circuit jumps.

Students see this with **one program** of one line, for a tunnel diode behind a resistor and a battery.

### One circuit, one battery voltage, three answers

| Rule | Diode voltage | Co-content there | What sel says |
|---|---:|---:|---|
| Solve from a cold start (0.1) | 0.3000 | 0.041445 | converged, certified |
| Solve from above (1.1) | 0.7414 | 0.040554 | converged, certified |
| The deeper of the two | 0.7414 | 0.040554 | |
| A circuit switched on from rest | 0.3000 | 0.041445 | |

Both solves are certified, each as "a strict local minimum". The circuit switched on from rest sits in the shallower valley.

### Teaching objective in one sentence

Students should leave able to read a bistable circuit off its landscape: where its states are, which starts and which histories lead to each, and at what setting a state ceases to exist.

---

## 2. The source

Included in [`handouts/tunnel.sel`](handouts/tunnel.sel). It is `tunnel.sel` from sel's gallery with its three numbers written in.

```math
\mathrm{tunnel}=\arg\min_{v\in\mathbb R}\ \frac{v^4}{4}-0.5\,v^3+0.3\,v^2+\frac{(v-V_b)^2}{2R_b},\qquad V_b=1.02,\quad R_b=10
```

```sel
Vb = 1.02
Rb = 10.0
v0 = 0.1

tunnel = @[v: R] v^4 / 4 - 0.5 * v^3 + 0.3 * v^2 + (v - Vb)^2 / (2 * Rb)

tunnel via newton start v: v0
```

```math
\text{tunnel}=\arg\min_{v}\ \Big[\tfrac14v^4-\tfrac12v^3+0.3\,v^2+\frac{(v-V_b)^2}{2R_b}\Big],\qquad
\text{whose stationary points satisfy}\quad v^3-1.5\,v^2+0.6\,v=\frac{V_b-v}{R_b}
```

Things to know before class:

- **The circuit is three parts in a loop:** a battery `Vb`, a resistor `Rb`, and a tunnel diode. `v` is the voltage across the diode.
- **The diode's law is `i = v^3 - 1.5 v^2 + 0.6 v`.** It rises, falls, and rises again: over a range of voltages, more voltage passes less current.
- **The function being minimised is the co-content:** the integral of the diode's law, `v^4/4 - 0.5 v^3 + 0.3 v^2`, plus the resistor's term. Setting its slope to zero gives Kirchhoff's law: the diode's current equals the current the resistor supplies.
- **`start v: v0`** is where the search begins.
- **Units are normalised.** Voltages and currents are of order one.

---

## 3. Measured results

Produced by the driver in section 9.

**Nine starts at battery 1.02.**

| Start | Ends at | Co-content there | Says |
|---:|---:|---:|---|
| 0.0 | 0.3000 | 0.041445 | converged, certified |
| 0.1 | 0.3000 | 0.041445 | converged, certified |
| 0.3 | 0.3000 | 0.041445 | converged, certified |
| 0.45 | 0.3000 | 0.041445 | converged, certified |
| 0.47 | 0.7414 | 0.040554 | converged, certified |
| 0.6 | 0.7414 | 0.040554 | converged, certified |
| 0.75 | 0.7414 | 0.040554 | converged, certified |
| 1.1 | 0.7414 | 0.040554 | converged, certified |
| 1.5 | 0.7414 | 0.040554 | converged, certified |

The two currents agree at three voltages: 0.3000, 0.4586 and 0.7414. No start ends at the middle one.

**The battery turned up from 0.90 to 1.10 and back, in steps of 0.01,** each solve starting from the previous answer. Rows where the three columns differ:

| Battery | Going up | Coming down | The deeper minimum |
|---:|---:|---:|---:|
| 0.95 | 0.2373 | 0.2373 | 0.2373 |
| 0.96 | 0.2438 | 0.6562 | 0.2438 |
| 0.98 | 0.2586 | 0.7000 | 0.2586 |
| 1.00 | 0.2764 | 0.7236 | equal depth |
| 1.02 | 0.3000 | 0.7414 | 0.7414 |
| 1.04 | 0.3438 | 0.7562 | 0.7562 |
| 1.05 | 0.7627 | 0.7627 | 0.7627 |

Going up, the low state lasts until battery 1.04 and is gone at 1.05. Coming down, the high state lasts until 0.96 and is gone at 0.95. The deeper minimum changes sides at 1.00.

**The circuit's own motion.** The driver also integrates `C dv/dt = (Vb - v)/Rb - i(v)` in numpy through the same ramp, waiting at each step. The sweep above agrees with it to `2e-06` at every battery voltage. Switched on from rest at battery 1.02, the same integration settles at 0.3000.

What sel prints from a cold start ([`handouts/start_0.1.witness.txt`](handouts/start_0.1.witness.txt)):

```text
argmin tunnel: objective 0.041445 via newton
  converged in 7 iterations, gradient norm 4.45e-13
  v = 0.3
  note: a strict local minimum: the Hessian at the solution is positive definite; global optimality is still not checked
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab00_tunnel.py lab00_out

The driver takes about 10 seconds. It checks the nine starts and the sweep against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `tunnel.sel`, the three `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** this lab is best done live. Every solve is instant.

```text
sel> :load handouts/tunnel.sel
sel> tunnel
sel> v0 = 1.1
sel> tunnel
sel> Vb = 1.05
sel> v0 = 0.3
sel> tunnel
```

[`handouts/tunnel_runs.npz`](handouts/tunnel_runs.npz) holds what the figures draw: the diode's law and the load line, the co-content at three battery voltages, and the sweep (`battery`, `up`, `down`, `deep`). The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: the circuit and its landscape

Draw the loop on the board. Show the left panel of [`handouts/two_valleys.png`](handouts/two_valleys.png):

<img src="handouts/two_valleys.png" width="760" alt="Left: current against diode voltage. The diode's curve rises to a hump at 0.27, falls to a dip at 0.73 and rises steeply. A straight line falling from 0.102 crosses it three times, near 0.30, 0.46 and 0.74. Right: co-content against diode voltage for three battery voltages. At 0.94 one valley at 0.23 and a flat shelf. At 1.02 two shallow valleys at 0.30 and 0.74 with a low rise between them at 0.46. At 1.06 a shelf near 0.4 and one valley at 0.77">

The curve is what the diode passes; the line is what the resistor can supply. They cross three times. Students say what each crossing is.

Then the source: one line. Have students differentiate it and recover the crossing condition. Then the right panel, middle curve: the same three crossings are two valleys and the rise between them.

### 15 to 30: two certified answers

Students run `tunnel` from `v0 = 0.1` and from `v0 = 1.1`, or read the handouts. Two answers, 0.3000 and 0.7414. Both say `converged`; both are certified.

Ask:

> sel certified both. Is one of them wrong?

Read the note: "a strict local minimum … global optimality is still not checked". The certificate is about the bottom of a valley. It makes no statement about other valleys. Compare the two values: 0.041445 and 0.040554. The cold start reached the shallower one.

### 30 to 45: the line between them

Put up the nine starts. Students find where the outcome flips: between 0.45 and 0.47. The middle crossing is at 0.4586.

Ask what the middle crossing is in the landscape, and why no start ends there. It is the top of the rise: a stationary point, a legitimate solution of Kirchhoff's law, and a state the circuit cannot hold. Starts on either side roll away from it.

A sentence for students:

> The unstable operating point is not a state of the circuit. It is the fence between the two states.

### 45 to 65: history

Now the physical question: which state is the real circuit in? Students predict what happens to the diode voltage as the battery is turned slowly up from 0.90 to 1.10, and then back down.

Show [`handouts/history.png`](handouts/history.png):

<img src="handouts/history.png" width="560" alt="Diode voltage against battery voltage. Going up, the voltage rises gently from 0.21 to 0.34 at battery 1.04 and then jumps to 0.76 at 1.05. Coming down, it stays high, falling gently to 0.66 at battery 0.96, then drops to 0.24 at 0.95. A dashed line for the deeper minimum follows the low branch up to battery 1.00 and the high branch from 1.01, crossing between them">

Going up, the voltage stays on the low branch until battery 1.04, then jumps. Coming down, it stays on the high branch until 0.96, then drops. Between 0.96 and 1.04 the circuit's state depends on which way the battery was last moved. That is memory.

The dashed line is the deeper minimum. It changes sides at 1.00. The circuit does not follow it in either direction.

Tell students how the sweep was made: each solve started from the previous answer. And that the driver checked it against the circuit's own equation of motion, integrated separately: they agree to `2e-06`.

### 65 to 80: the failure in the landscape

Return to the right panel of `two_valleys.png`. At battery 0.94 there is one valley, on the left, and a shelf where the right one will form. At 1.02, two. At 1.06, the left valley has filled in to a shelf and only the right remains.

Ask what happens to a circuit sitting in the left valley as the battery passes from 1.04 to 1.05. Its valley ceases to exist. It does not drift; it goes to the only state left, a jump of 0.42 in one step of 0.01.

Ask what an engineer would call each of these: a designed memory cell uses the two valleys on purpose; an amplifier biased near 1.04 has a latch-up hazard. The landscape is the same; the difference is intent.

### 80 to 90: exit ticket

Students answer on paper:

1. A solver reports a certified operating point. What have you learned about the circuit's other operating points?
2. You are given a circuit at battery 1.00 and nothing else. Which state is it in?
3. Sketch the landscape at the battery voltage where the low state disappears.

Expected: nothing. It cannot be known without the history. A single valley on the right with a horizontal shelf (an inflection) on the left where the valley and the rise have merged.

---

## 6. What students hand back

One page, using the tables in section 3 and both figures.

1. State the three rules for choosing an operating point and, at battery 1.02, what each gives.
2. From the table of starts, bracket the unstable operating point. Explain why bisection on the outcome finds it.
3. From the sweep, give the range of battery voltages over which the circuit has memory, to the resolution of the sweep.
4. A simulator finds the operating point by solving from a start of zero. For which battery voltages in the sweep does it report the state a circuit ramped down from 1.10 would be in?

**Grading.** For question 2: between 0.45 and 0.47; the outcome changes only at the fence. For question 3: 0.96 to 1.04. For question 4: a start of zero gives the low branch wherever it exists, so it agrees with the ramped-down circuit only at 0.95 and below, and at 1.05 and above. The driver asserts that a solve from zero matches the going-up column at every battery voltage. A student who says the certified answer is "the" operating point has missed the lab.

---

## 7. Instructor notes

- **The exact switching voltages are 0.9570 and 1.0430,** from setting the slope of the cubic's left side to zero by hand. The driver does not compute them; the sweep brackets them at 0.95 to 0.96 and 1.04 to 1.05.
- **Equal depth at battery 1.00** is exact for this diode law, whose curve is symmetric about `v = 0.5`. The driver treats two minima within `1e-9` of each other as a tie.
- **The check against the circuit's own motion** uses forward Euler with a step of 0.01 and 40,000 steps at each battery voltage, and a tolerance of `1e-4`. Near the switching voltages the circuit settles slowly; the largest disagreement, `2e-06`, is there.
- **"A circuit switched on from rest" in the table of section 1** is the driver's integration of the circuit's motion from `v = 0` at battery 1.02, which it asserts settles within `1e-4` of 0.3000.
- **The capacitor is not in the program.** It appears only in the driver's check, as the thing that makes the circuit move. Its size sets how fast the circuit moves and not where it ends.
- **This is the gallery example's "honest boundary":** selection is not simulation once the device remembers. The lab's continuation sweep is one way to put the history back.

---

## 8. Checklist

- [ ] The driver runs and prints `all 9 starts and the sweep match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `tunnel.sel`, the three `*.witness.txt` files, and the figures in `handouts/`.
- [ ] Students have predicted the up-and-down sweep before `history.png` is shown.

---

## 9. The driver

[`lab00_tunnel.py`](lab00_tunnel.py). It needs only sel (which comes with sellab) and numpy, and reads `handouts/tunnel.sel`. It writes the program, three files holding what sel printed, and `tunnel_runs.npz` into the folder it is given, along with a `summary.md` holding the tables of section 3.
