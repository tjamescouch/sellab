# Verifying hardware, lab 04: the first wrong wire

## From "it fails" to the line that is wrong

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in electrical engineering, computer engineering or computer science.
**Prerequisites:** [lab 00](../lab00-one-pass/README.md) and [lab 01](../lab01-two-simulators/README.md).
**Tested against:** sel2rtl 0.5.3 at commit `2b8e020`; sel at commit `b264961` and at `49f054a`, with identical output on both; owaveform 0.2.0 on Node 25.7.0; Icarus Verilog 13.0; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

A failing testbench says that the output is wrong and when. It does not say where in the circuit, and "when" can be late: one of lab 00's faults puts a wrong value on a wire at step 0 and the testbench first reports at step 74. A simulator knows every wire at every moment. Run the faulty module beside a good one, and ask one question of every signal: when does it first differ? By the end of a run, between 3 and 41 of the module's 44 signals differ. One rule cuts that down: **a suspect is a signal that goes wrong while everything it is computed from is still right.** For 49 of the 50 faults the testbench catches, that rule leaves exactly one suspect, and it is the edited line. For the 50th it leaves the eight registers, and the edit was to the clock edge they share.

Students see this with **one module** and lab 00's 68 faults.

### The rule on 68 faults

| | Faults | One suspect, the edited line | Eight suspects, the registers | No signal differs |
|---|---:|---:|---:|---:|
| the testbench catches | 50 | 49 | 1 | 0 |
| the testbench misses | 18 | 9 | 0 | 9 |

### How long the testbench takes to notice

| Steps from the first wrong wire to the first `MISMATCH` | 0 | 1 | 2 | 3 to 8 | 74 |
|---|---:|---:|---:|---:|---:|
| Faults, of the 50 caught | 13 | 26 | 4 | 6 | 1 |

### Teaching objective in one sentence

Students should leave able to go from a failing output back to a cause by looking for the earliest difference and checking a signal's inputs before blaming it, and able to say what the method needs: a circuit known to be right, to compare with.

---

## 2. The source

The module is lab 00's `fir8.v`, built from [`handouts/fir.sel`](handouts/fir.sel). The part of it this lab reads most:

```verilog
  wire signed [23:0] p_6 = 12'sd266 * d_x_3;
  wire signed [23:0] p_6r = p_6 + 24'sd512;
  wire signed [11:0] p_6s = p_6r >>> 10;
  wire signed [11:0] q_7 = p_5s + p_6s;
  wire signed [11:0] q_8 = q_4 + q_7;
```

```math
\mathrm{suspect}(w)\iff w\ \text{differs first at time}\ T_w\ \ \text{and}\ \ T_v > T_w\ \ \text{for every}\ v\ \text{that}\ w\ \text{is computed from}
```

where $T_v$ is the first time signal $v$ differs between the two runs, and is infinite if it never does. For a register, which takes its value at a clock edge from what its source was before the edge, the condition on its source is $T_v \ge T_w$.

Things to know before class:

- **The module has 44 signals of its own:** 36 wires and 8 registers. Each wire is computed from the one or two signals in its expression. Each register loads one signal at the clock edge.
- **owaveform records every change** of every signal: the time, the new value, and which bits are unknown. The lab's tool, [`first_difference.mjs`](first_difference.mjs), runs two versions of a module under the same testbench and prints, for each signal, the first time the two records differ.
- **A step** is one comparison by the generated testbench. A wire that goes wrong "at step 3" is first wrong in time for the testbench's comparison at step 3, whether or not the output is wrong yet.
- **"Reset"** as a time means before the first step, while `rst` is still high.

---

## 3. Measured results

Produced by the driver in section 9. One entry per fault is in [`handouts/suspects.txt`](handouts/suspects.txt). Three of them:

```text
21  a constant off by one: 266 -> 267, the constant on d_x_3
      the testbench: MISMATCH at step 4
      signals that differ by the end: 9; the first at step 2; suspects: p_6
64  a delay register that never loads: d_x_3 keeps its value
      the testbench: MISMATCH at step 3
      signals that differ by the end: 29; the first at step 2; suspects: d_x_3
53  the falling clock edge: posedge -> negedge
      the testbench: MISMATCH at step 0
      signals that differ by the end: 41; the first at step reset; suspects: d_x_1, d_x_2, d_x_3, d_x_4, d_x_5, d_x_6, d_x_7, r_y
```

The two tables of section 1 are the driver's. Across the 50 caught faults the number of signals that differ by the end runs from 3 to 41, with a median of 8.

**The 18 the testbench misses.** In 9, no signal differs at any time: the nine edits of `>>>` to `>>`. In the other 9 a signal does differ, the rule names the edited line, and the output never shows it: the rounding term on the product that is always zero, and the eight reset values.

**The slowest to be noticed:** fault 1, the constant on `r_y` changed from 0 to 1. Its wire `p_1` differs from step 0. The testbench reports at step 74.

---

## 4. Setup

**Instructor machine**

    pip install sel2rtl sellab
    brew install icarus-verilog node          # or your system's packages
    npm install @owaveform/kernel @owaveform/grammar
    python3 lab04_first_wrong_wire.py lab04_out

Run the last two lines from the same folder, or name the folder that holds `node_modules` in `OWAVEFORM_FROM`. The driver takes about 15 seconds. It checks every count against pinned values. If it fails, update this document before teaching.

**Students** need the handouts: lab 00's `fir8.v` and `faults.txt`, `suspects.txt`, and the figures in [`handouts/`](handouts/).

**Laptop variant.** With Node and owaveform's packages installed, a student edits a copy of lab 00's `fir8.v` and runs, from this folder:

```sh
node first_difference.mjs ../lab00-one-pass/handouts/fir8.v my_fir8.v ../lab00-one-pass/handouts/fir8_tb.v
```

The tool prints the first time each signal differs, in simulation time. A clock is 10 units and step 0's comparison is at time 20. To look at the waves themselves, `sel2rtl build handouts/fir.sel --link` prints an address that opens the module and its testbench in owaveform in a browser.

[`handouts/wrong_wire_runs.npz`](handouts/wrong_wire_runs.npz) holds what the figures draw: for fault 1 and steps 0 to 99, the wire `p_1` in the unedited and the edited module and the difference between their outputs (`p1_good`, `p1_edited`, `y_gap`); and, for the 50 caught faults in order of how many signals differ, that number and the number of suspects (`differ`, `named`). The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: what a failure says

Hand a student pair a module with one of lab 00's faults in it and do not say which. They run the testbench:

```text
MISMATCH y at step 4: got -234 want -233
```

Ask what they know. The output is off by one, at step 4. Ask what they do not know. Which of 36 wires and 8 registers is at fault.

Collect the ways they would look. Reading the whole file. Printing some wires. Both work on 80 lines and neither works on 8000.

The simulator already has what is needed. It computed every signal at every moment, and threw nearly all of it away to print one line.

### 15 to 35: the earliest difference

Run the same testbench on the good module and the faulty one, and keep everything. For each signal, find the first time the two runs disagree.

For fault 21, nine signals differ by the end. Write them on the board with their first step:

- `p_6`, `p_6r`: step 2
- `p_6s`, `q_7`, `q_8`, `q_16`, `q_17`, `n_y`: step 3
- `r_y`: step 4

Students read the module and draw the nine as a chain: `p_6` feeds `p_6r`, which feeds `p_6s`, and so on to `r_y`.

Ask which is at fault. The earliest? Two are tied: `p_6` and `p_6r` both differ at step 2. Wires have no delay, so a wrong wire and the wire it feeds can go wrong at the same instant.

So "earliest" is not enough. Look at each candidate's inputs.

- `p_6r` is computed from `p_6`. `p_6` is wrong at that time. `p_6r` may be an honest calculation on a bad input.
- `p_6` is computed from `d_x_3` and a constant. `d_x_3` never differs. So `p_6` got good inputs and produced a wrong value.

One suspect: `p_6`. Its line: `12'sd267 * d_x_3`.

The rule for students:

> A suspect is a signal that goes wrong while everything it is computed from is still right.

Notice what the output said and when. `p_6` was wrong at step 2, by one times `d_x_3`: too little, that step, to change the rounded value `p_6s`. At step 3 it was enough, and the sum was wrong. At step 4 the register carried the sum to the output, and the testbench spoke.

### 35 to 55: registers, and a fault with eight suspects

Fault 64: the register `d_x_3` never loads. By the end, 29 signals differ. The rule needs one adjustment for a register: it takes its value at a clock edge, from what its source was just before. So a register is a suspect if it goes wrong when its source had not gone wrong before that edge.

`d_x_3` first differs at step 2. Its source, `d_x_2`, never differs. One suspect.

Students apply the rule by hand to `d_x_4`, which also differs: its source `d_x_3` went wrong a step earlier. Not a suspect.

Now fault 53. The testbench fails at step 0. 41 signals differ. The rule gives eight suspects: every register, all first wrong during reset.

Ask what eight registers going wrong together, each with good inputs, points to. Something they share. They share one line: `always @(posedge clk)`. The edit was to that line. The rule cannot name a line that is not a signal, and it has named everything that line governs.

Show [`handouts/one_suspect.png`](handouts/one_suspect.png):

<img src="handouts/one_suspect.png" width="560" alt="For the 50 faults the testbench catches, ordered by how many signals differ, two curves against fault number. Signals that differ by the end of the run rises from 3 to about 9 over the first 42 faults and then steeply to 41. Suspects is flat at 1 for 49 faults and 8 for the last">

Across all 50 caught faults: between 3 and 41 signals differ, and the rule leaves one suspect in 49 and the eight registers in the 50th. In every case it points at the edit.

### 55 to 70: wrong long before the output is

Fault 1: on the line `p_1 = 12'sd0 * r_y` the constant is 1. The output is fed back into the sum, by mistake.

Students predict when the testbench reports. It reports at step 74.

Show [`handouts/wrong_long_before.png`](handouts/wrong_long_before.png):

<img src="handouts/wrong_long_before.png" width="760" alt="Two panels against step 0 to 99. Left, the wire p_1: in the unedited module it is always 0; in the edited module it follows the output, swinging between about minus 520 and plus 570, with dashed lines at plus and minus 512. It first crosses a dashed line at step 73. Right, the edited output minus the unedited: zero until step 74, then plus 1 for two steps, zero, and minus 1 for two steps near step 80">

The wire is wrong from step 0. It is then rounded: any value between -512 and 512 becomes zero. For 73 steps the output stays small enough that the mistake rounds away. At step 73 `p_1` reaches 572, and one step later the output is off by one.

Recall lab 00: on the quieter stream this fault was never caught at all. On the lab's stream the output's largest value is 753. One sixteenth of that is nowhere near 512.

Show the second table of section 1. For 13 faults the testbench speaks at the step the wire goes wrong; for 26, one step later; and it can be 74.

So the comparison of wires sees a fault sooner than the output does, and sees some that the output never shows. In the 18 the testbench missed, 9 have a signal that differs: the eight reset values and a rounding term. The other 9 have no difference anywhere, which agrees with the proof of lab 03 that they are the same circuit, on this stream.

### 70 to 80: what the method needs

Ask what was assumed throughout. A second module known to be right, to compare with.

Here that was free: the compiler's module, which the proof of lab 03 ties to the program. When is there no such module? When the Verilog is written by hand, as in lab 02. Then the reference gives only the output, and the first wrong wire must be found by working out what each wire should be. The rule still guides the search: start at the output, walk back through the inputs, and stop at the first signal whose inputs are right and whose value is not.

And one edit was planted each time. Two faults give two chains of wrong signals. The rule still finds a signal with good inputs and a bad value; it finds the earliest fault first, and the second after the first is repaired. This lab did not test that.

### 80 to 90: exit ticket

Students answer on paper:

1. 29 signals differ. How do you choose which to look at?
2. Two wires first differ at the same instant. How do you tell which is at fault?
3. The testbench reported at step 74 for a wire wrong from step 0. Why so late?

Expected: the one that went wrong while its inputs were still right. The one whose inputs do not differ; the other is computing on a wrong input. The wrong value was rounded to zero until the output grew past half a rounding step.

---

## 6. What students hand back

One page, using the tables in sections 1 and 3, both figures and `suspects.txt`.

1. For fault 21, list the nine signals that differ in the order the fault reaches them, and apply the rule to the first two.
2. For fault 64, explain why `d_x_3` is a suspect and `d_x_4` is not.
3. For fault 53, explain what eight suspects mean.
4. From `wrong_long_before.png`, explain steps 0 to 74 of fault 1.
5. State what the method needs that a testbench does not, and what it gives that a testbench does not.

**Grading.** For question 1: `p_6`, `p_6r`, `p_6s`, `q_7`, `q_8`, `q_16`, `q_17`, `n_y`, `r_y`; `p_6`'s inputs are right and `p_6r`'s are not. For question 2: a register's source before the edge; `d_x_2` never differs, `d_x_3` differs before `d_x_4` does. For question 3: a shared cause that is not a signal; here the clock edge. For question 4: wrong at once, rounded to zero while under 512, visible one step after it passes 512. For question 5: needs a circuit known to be right; gives a place and an earlier time. A student who names the earliest signal without checking its inputs has half the method.

---

## 7. Instructor notes

- **The rule is the lab's own,** written in the driver in a dozen lines. It is not a feature of owaveform or sel2rtl. What owaveform supplies is the record of every change.
- **It was tested on single edits to one small module.** 49 of 50, and the 50th by its shared line, is a result about these 68 faults.
- **The driver knows what each wire is computed from** by reading the good module's text with two patterns that fit this generated Verilog. A hand-written module would need a real parser.
- **"No signal differs" is on this stream.** For the nine `>>>` edits the proof of lab 03 says more: the same circuit for every input.
- **Unknown values count as differences.** With the clock-edge fault, the registers are unknown in one run and zero in the other during reset; that is their first difference.
- **Times and steps.** The tool prints simulation time. The driver turns a time into the first step whose comparison comes after it. The testbench compares on falling edges from time 20, every 10 units.
- **The `--link` address** opens the hosted owaveform page with the sources in the address. I checked that the command prints the address; I did not open it in a browser for this lab. The hosted page follows owaveform's main branch, which may differ from the 0.2.0 packages the driver uses (lab 01's notes).
- **The rounding term on the zero product** (fault 2) is a case where a wire differs, `p_1r`, and the proof of lab 03 still says the same circuit. The proof compares what the registers load, and `p_1r` rounds to the same value either way.
- **The quiet stream was not run in this lab.** The remark about it in section 5 is arithmetic from the largest output on the lab's stream.
- **Identical on both sel versions.**

---

## 8. Checklist

- [ ] The driver runs and prints `all 68 faults match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: lab 00's `fir8.v`, `suspects.txt`, and the figures in `handouts/`.
- [ ] Students have predicted when the testbench reports fault 1 before `wrong_long_before.png` is shown.

---

## 9. The driver

[`lab04_first_wrong_wire.py`](lab04_first_wrong_wire.py) and [`first_difference.mjs`](first_difference.mjs). They need sel2rtl, Icarus Verilog, Node, owaveform's packages and numpy. The driver reads `handouts/`, imports lab 00's driver for the fault list, runs each fault beside the unedited module in owaveform, applies the rule, and writes `suspects.txt`, `wrong_wire_runs.npz`, and a `summary.md` holding the first table of section 1.
