# Verifying hardware, lab 00: fifty of sixty-eight

## A pass is as strong as the faults it would have caught

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in electrical engineering, computer engineering or computer science.
**Prerequisites:** [Fixed-Point Hardware, lab 01](../../fixed-point-hardware/lab01-fir8/README.md), which built this filter. Enough Verilog to read a module of wires and registers; the session explains the rest.
**Tested against:** sel2rtl 0.5.3 at commit `2b8e020` (its main branch); sel at commit `b264961` (its main branch) and at `49f054a` (a working checkout), with identical Verilog, testbench and fault list on both; Icarus Verilog 13.0; yosys 0.72; z3 5.5.0; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

The build of the eight-tap filter ends with a line that says the Verilog and the reference agree on every bit of 301 steps. That is a pass. How much is it worth? One way to find out is to break the Verilog on purpose and see whether the pass turns into a failure. Of 68 single-edit faults, the testbench catches 50. The other 18 are not all the same kind of miss: 10 are edits that change nothing, 7 change the circuit's state and never its output, and 1 changes the output at a moment the testbench does not look. Make the input stream quieter, or shorter, and one more gets through: a real fault, on a filter that passes.

Students see this with **one module**, its testbench, and a list of 68 edits.

### Sixty-eight planted faults

| Kind of fault | Planted | Not caught: the lab's stream | Not caught: one sixteenth as loud | Not caught: the first 12 steps |
|---|---:|---:|---:|---:|
| a constant off by one | 17 | 0 | 1 | 1 |
| a rounding term dropped | 9 | 1 | 1 | 1 |
| a shift by 9, not 10 | 9 | 0 | 0 | 0 |
| a shift that does not keep the sign | 9 | 9 | 9 | 9 |
| an add turned to a subtract | 8 | 0 | 0 | 0 |
| the falling clock edge | 1 | 0 | 0 | 0 |
| the output's reset value | 1 | 1 | 1 | 1 |
| a delay register's reset value | 7 | 7 | 7 | 7 |
| a delay register that never loads | 7 | 0 | 0 | 0 |
| **all** | **68** | **18** | **19** | **19** |

### The eighteen the lab's stream does not catch

| What they are | How many | How we know |
|---|---:|---|
| the same circuit as before the edit | 10 | sel2rtl's proof (yosys and z3) says so |
| a different circuit whose output never differs | 7 | the proof says different; side by side on 5000 random inputs, the outputs never differ |
| a different output, where the testbench does not look | 1 | a testbench with one added line catches it |

### Teaching objective in one sentence

Students should leave able to say what a passing testbench compared with what, to measure a testbench by planting faults, to sort the faults it misses into harmless, unobservable and unobserved, and to see that the input stream is part of the test.

---

## 2. The source

The program is [`handouts/fir.sel`](handouts/fir.sel), from the fixed-point course:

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
y_t=\sum_{i=0}^{7} h_i\,x_{t-1-i},\qquad h=\arg\min_h\ \frac1T\sum_t\big(\mathrm{target}_t-y_t\big)^2
```

`sel2rtl build` reads it with a sidecar, [`handouts/fir.json`](handouts/fir.json) (a 12-bit word with 10 bits after the point), and a data file, and writes two Verilog files, both in the handouts:

- [`handouts/fir8.v`](handouts/fir8.v), the module. Eight registers (the output `r_y` and seven delays `d_x_1` to `d_x_7`), nine multiplies by constants, and the adds between them.
- [`handouts/fir8_tb.v`](handouts/fir8_tb.v), the testbench. It holds the 301 input words, and the 301 words the output must take, one per clock.

Things to know before class:

- **One multiply, in the module's own words.** `p_2 = 12'sd82 * in_x` multiplies the input by the constant 82 (the tap 0.08, times 1024). `p_2r = p_2 + 24'sd512` adds half an LSB, and `p_2s = p_2r >>> 10` shifts right by 10 bits, keeping the sign. Together the last two round the product to the nearest word.
- **The first multiply is by zero.** `p_1 = 12'sd0 * r_y` comes from the `0.0 * y[t-1]` in the program. It contributes nothing.
- **The testbench** drives the clock, holds `rst` high until time 12, then on every falling clock edge compares the output with the next expected word. It prints `MISMATCH` for the first few that differ, and at the end `RTL OK` or `RTL FAIL`.
- **Where the expected words come from.** The compiler computed them, with its own integer arithmetic, from the same graph it wrote the Verilog from.
- **A planted fault** is one edit to one line of `fir8.v`. The full list, with what each testbench said, is [`handouts/faults.txt`](handouts/faults.txt).

---

## 3. Measured results

Produced by the driver in section 9.

What `sel2rtl build` prints ([`handouts/build.txt`](handouts/build.txt)):

```text
fir8: built from fir.sel, Q2.10 in a 12-bit word, 301 steps
  solved in software and baked in: h = [0.07999999613166188, 0.1500000014255904, 0.2200000001195368, 0.26 ...
  against SEL's own float answer: off by at most 0.00257 (the sidecar allows 0.02)
  multipliers or tables: 9
  wrote out/fir8.v, out/fir8_tb.v, out/fir8_report.json, out/fir8_traces.npz
  Icarus Verilog version 13.0 (v13_0): the Verilog and the integer reference agree on every bit of 301 steps
```

**The three testbenches.** The lab's stream is the one above: 301 samples reaching 1.0. "One sixteenth as loud" is the same stream and target divided by 16, built again; the module comes out identical, and only the testbench differs. "The first 12 steps" is the lab's testbench stopped after 12 comparisons. The counts are in the first table of section 1.

**When the faults are caught.**

| | At step 0 | By step 8 | By step 43 | By step 74 | By step 171 | In all |
|---|---:|---:|---:|---:|---:|---:|
| the lab's stream | 13 | 49 | 49 | 50 | 50 | 50 |
| one sixteenth as loud | 12 | 37 | 47 | 47 | 49 | 49 |

**The one fault that the lab's stream catches and the other two do not:** the constant 0 on `r_y` changed to 1. On the lab's stream the edited module's output differs from the unedited one's at 10 of 301 steps, each by one LSB, the first at step 74. On the quiet stream it differs at none.

**The eighteen.** The proof calls 10 the same circuit: the nine shifts that do not keep the sign, and the rounding term dropped from the multiply by zero. It calls 8 different: the eight reset values. A testbench with one added line, which also compares the output with zero while reset is held, catches one of the eight: the output's own reset value. The other seven, run side by side with the unedited module on 5000 random inputs and compared on every clock, reset included, never differ at the output.

---

## 4. Setup

**Instructor machine**

    pip install sel2rtl sellab
    brew install icarus-verilog yosys        # or your system's packages
    python3 lab00_one_pass.py lab00_out

The driver takes about 15 seconds. It checks every count against pinned values. If it fails, update this document before teaching.

**Students** need the handouts: `fir.sel`, `fir.json`, `fir8.v`, `fir8_tb.v`, `build.txt`, `faults.txt`, and the figures in [`handouts/`](handouts/).

**Laptop variant.** With sel2rtl and Icarus Verilog installed, from this folder:

```sh
sel2rtl build handouts/fir.sel
iverilog -o a.vvp out/fir8.v out/fir8_tb.v && vvp a.vvp
```

Students then edit `out/fir8.v` by hand and run the second line again. Changing `12'sd31` to `12'sd32` gives:

```text
MISMATCH y at step 7: got -248 want -247
MISMATCH y at step 8: got -238 want -237
MISMATCH y at step 11: got -276 want -275
MISMATCH y at step 14: got -108 want -107
RTL FAIL: 133 errors
```

[`handouts/one_pass_runs.npz`](handouts/one_pass_runs.npz) holds what the figures draw: the number of faults caught by each step on the loud and the quiet stream (`caught_by_loud`, `caught_by_quiet`), and for one fault the edited module's output minus the unedited one's, in LSBs, on each stream (`difference_loud`, `difference_quiet`). The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: what agreed with what

Show the build's last line: the Verilog and the integer reference agree on every bit of 301 steps.

Ask what was compared. Students open `fir8_tb.v` and find the two tables: `m_x`, the inputs, and `e_y`, the expected outputs. Then the one line that does the work: on each falling clock edge, if the output is not `e_y[t]`, count an error.

Ask where `e_y` came from. Nobody typed it. The compiler computed those words, in integers, from its own description of the circuit, and then wrote the Verilog from the same description.

So the pass says: Icarus Verilog, reading the Verilog text, got the same 301 words as the compiler's arithmetic. It checks the step from the compiler's description to Verilog text. Whether that description is the program is a different check: the line above it, `off by at most 0.00257` against sel's float answer.

Ask: if I had made a mistake in the Verilog, would this have caught it?

### 15 to 35: break it and see

The honest way to answer is to make mistakes. Students do the laptop variant, or watch: change one constant, `31` to `32`, and run. `RTL FAIL: 133 errors`, the first at step 7.

Why step 7 and not step 0? The constant 31 multiplies `d_x_7`, the sample from seven clocks ago. Before step 7 that register holds zero.

Now do it systematically. The driver makes 68 edits, each to one line: every constant up one and down one, every rounding term dropped, every shift changed, every add turned to a subtract, every reset value, every delay register frozen, the clock edge. It runs the same testbench on each.

Students predict how many of the 68 are caught. Take numbers.

Fifty. Show the first table of section 1, lab's-stream column.

Then [`handouts/caught_by_step.png`](handouts/caught_by_step.png), blue curve:

<img src="handouts/caught_by_step.png" width="560" alt="Faults caught so far against step of the testbench, with a dashed line at 68 planted. The lab's stream: 13 at step 0, rising steeply to 49 by step 8, flat until one more at step 74, then flat at 50. One sixteenth as loud: 12 at step 0, 37 by step 8, climbing slowly to 47 by step 43, then two more near step 170, ending at 49">

Thirteen are caught on the first comparison. Forty-nine by step 8, once every register has held a sample. The fiftieth waits until step 74. Then nothing more in 226 steps.

### 35 to 55: the eighteen

Eighteen edits to the Verilog, and the testbench still says `RTL OK` for each. Students look at which kinds (the table) and propose why.

**Nine: a shift that does not keep the sign.** `>>>` became `>>`. On a negative number these give different results. But the result is then cut to 12 bits, and the bits that differ are above the cut. The edit changes nothing that is kept.

**One: the rounding term on the multiply by zero.** Zero plus 512, shifted right by 10, is zero. So is zero plus zero.

Can we be sure these ten change nothing, for every input and not only this stream? Simulation cannot say. sel2rtl has a second kind of check, the subject of lab 03: yosys reads the Verilog and z3 proves, for every register state and every input, that it computes what the compiler's description computes. For these ten it says: proved. They are the same circuit. No testbench could catch them, and none should.

**Eight: reset values.** A register that should be zero after reset is one. The proof says these are different circuits. So why does the testbench pass?

Seven are delay registers. After reset each holds 1, one LSB, where it should hold 0. Each is multiplied by a constant of at most 266, half an LSB is added, and the product is shifted right by 10: `(266 + 512) >> 10 = 0`. The stray 1 never reaches the output, and within seven clocks it has been shifted out. The driver ran each of the seven beside the unedited module on 5000 random inputs: the outputs never differ.

One is the output register itself, `r_y`. This one does show at the output: it is 1 where it should be 0, from reset until the first clock. Students find why the testbench misses it, in `fir8_tb.v`: comparisons happen only when `rst` is low, and by the first one the register has already been loaded. Nobody looks at the output during reset.

One added line fixes that: on a falling edge while `rst` is high, the output must be zero. With it, the testbench catches this fault.

Fill in the second table of section 1 together. Three different reasons for a miss:

- **harmless:** nothing changed (10);
- **unobservable:** something changed, and it cannot be seen from outside (7);
- **unobserved:** something changed, it can be seen, and the test did not look (1).

Only the third is a weakness of the testbench.

### 55 to 75: the stream is part of the test

Same module, same 68 faults, a different input. The stream is divided by 16 and the filter built again. The Verilog is identical: the driver checks.

Nineteen survive now. Orange curve of the same figure: the quiet stream also catches more slowly, 37 by step 8 against 49.

The new survivor: the constant 0 on `r_y` became 1. That is a real fault. It feeds a thousandth of the output back into the filter.

Show [`handouts/one_fault_two_streams.png`](handouts/one_fault_two_streams.png):

<img src="handouts/one_fault_two_streams.png" width="760" alt="The edited module's output minus the unedited one's, in LSBs, against step. On the lab's stream it is zero except for short spikes of plus or minus one LSB near steps 74 to 81, 123 to 127 and 275. On the stream one sixteenth as loud it is zero at every step">

On the lab's stream it shows at 10 steps of 301. On the quiet stream, never.

Students work out why from the rounding: `(1 * y + 512) >> 10` is zero unless `y` is at least 512, half of full scale. The lab's stream takes the output that high ten times. The quiet one never does.

The short testbench, the lab's stream stopped at 12 steps, misses the same fault for a plainer reason: the first time it shows is step 74.

A sentence for students:

> The module passed on the quiet stream with a fault in it. The pass was true: on that stream, the faulty module is correct.

### 75 to 90: exit ticket

Students answer on paper:

1. What two things did the passing testbench compare?
2. A fault is planted and the testbench still passes. Give three different things that could mean.
3. Your testbench catches 50 of 68 planted faults. A colleague's catches 55 of 68 on the same module. What would you want to know before saying theirs is better?

Expected: the output of the Verilog as Icarus Verilog runs it, and words the compiler computed from its own description of the circuit. The edit changed nothing; it changed something that cannot be seen at the output; it changed the output and the test did not look, or the stream did not provoke it. Which faults: if their extra five are among the ten that change nothing, something is wrong with their count; what matters is the faults that can be seen.

---

## 6. What students hand back

One page, using the tables in sections 1 and 3, both figures and `faults.txt`.

1. State what the build's `agree on every bit` line compares, and what it does not.
2. From `faults.txt`, pick one fault caught at step 0 and one caught later, and explain the difference.
3. Sort the 18 survivors of the lab's stream into the three kinds, with the evidence for each.
4. Explain, with the rounding arithmetic, why the quiet stream cannot catch the constant 0 changed to 1.
5. Propose a stream that would catch a fault sooner than the lab's stream does, and say which fault.

**Grading.** For question 1: Verilog against the compiler's integer arithmetic, on this stream; not the program against the Verilog directly, and not other streams. For question 3: 10, 7 and 1, with the proof, the side-by-side run and the added line. For question 4: `(y + 512) >> 10` is zero for `y` below 512, and the quiet output stays far below it. For question 5, for example a stream that starts at full scale, for the fault first caught at step 74. A student who reports "50 of 68, so the testbench is 74% good" has missed the lab: of the 51 faults that can be seen at the output, it catches 50.

---

## 7. Instructor notes

- **What this lab calls a planted fault** is usually called a mutant, and the method mutation testing. The ten that change nothing are equivalent mutants.
- **"Never differ" for the seven delay registers** rests on two things: the side-by-side run (5000 random inputs, compared on every clock) and the arithmetic in section 5. The arithmetic covers every input: a stray 1 times any of this filter's constants rounds to zero. The side-by-side run alone would not.
- **The proof compares state, not outputs.** That is why it calls the seven different. A failed proof does not always mean a wrong output. Lab 03 returns to this.
- **The output's reset value is not checked by the generated testbench.** This is a property of sel2rtl's testbench, which starts comparing after the first clock. `sel2rtl build --prove` does check reset values, by proof. Without `--prove`, nothing does.
- **The added line** compares the output with a literal zero during reset. A generated testbench would compare with the register's declared base value.
- **The fault list is mine,** nine kinds that can be made by editing one line of this module. A different list would give different counts. The driver's list is in `faults.txt`.
- **The quiet stream** is the lab's stream and target both divided by 16, so the solved taps are the same, and the driver asserts that the module is identical.
- **Random inputs in the side-by-side run** come from Icarus Verilog's `$random`, which gives the same sequence each run.
- **Identical on both sel versions:** the module, the testbench and the fault list, byte for byte. The solved taps differ past the eighth decimal place and round to the same constants.

---

## 8. Checklist

- [ ] The driver runs and prints `all 68 planted faults match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `fir.sel`, `fir8.v`, `fir8_tb.v`, `build.txt`, `faults.txt`, and the figures in `handouts/`.
- [ ] Students have predicted how many of the 68 are caught before the table is shown.

---

## 9. The driver

[`lab00_one_pass.py`](lab00_one_pass.py). It needs sel2rtl, Icarus Verilog, yosys and numpy, and reads `handouts/fir.sel`, `fir.json` and `fir_data.npz`. It builds the filter, plants the faults, runs three testbenches on each, asks the proof about the survivors, and runs the side-by-side check. It writes the module, the testbench, what the build printed, the fault list and `one_pass_runs.npz` into the folder it is given, along with a `summary.md` holding the first table of section 1.
