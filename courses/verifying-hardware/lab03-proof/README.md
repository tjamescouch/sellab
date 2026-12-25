# Verifying hardware, lab 03: every input

## A million random clocks did not find it; the proof did, at once

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in electrical engineering, computer engineering or computer science.
**Prerequisites:** [lab 00](../lab00-one-pass/README.md) and [lab 01](../lab01-two-simulators/README.md). No prior knowledge of formal verification.
**Tested against:** sel2rtl 0.5.3 at commit `2b8e020`; sel at commit `b264961` and at `49f054a`, with identical output on both; Icarus Verilog 13.0; owaveform 0.2.0 on Node 25.7.0; yosys 0.72; z3 5.5.0; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

Everything so far has been simulation: run the circuit on some inputs and look. However many simulators agree, they agree about the inputs that were tried. Here is a fault that changes the filter's output only when the input is the same particular word on two clocks running. The generated testbench passes it. A second simulator passes it. A million random inputs, compared against the unedited module on every clock, never show it. sel2rtl's proof rejects it in a fraction of a second, because the proof is not about any inputs in particular: it is about all of them. But a proof answers the question it was asked, about the things it was told. This lab also looks at what that question is, and at a second proof whose answer depends entirely on a promise in the sidecar.

Students see this with **one module**, two planted faults, and two proofs.

### Two faults that need particular inputs

| The output is wrong when | Generated testbench, Icarus Verilog | owaveform | Clocks that differ in 5000 random | In 1,000,000 | The proof |
|---|---|---|---:|---:|---|
| the input word is 777 | passes | passes | 1 | 228 | rejects |
| the input word is 777 twice running | passes | passes | 0 | 0 | rejects |

### The testbench and the proof on lab 00's 68 faults

| | The proof rejects | The proof says: the same circuit |
|---|---:|---:|
| the testbench catches | 50 | 0 |
| the testbench misses | 8 | 10 |

### The second proof: no value leaves the word

| The sidecar promises the input stays within | The answer |
|---|---|
| 1 | proved |
| 1.5 | proved |
| 1.7 | not proved |
| 2 | refused: the promise does not fit the word |
| nothing | not checked |

### Teaching objective in one sentence

Students should leave able to say what simulation can and cannot establish, to read a proof's claim for exactly what it covers, to tell proved from refuted from not decided, and to see that a proof about inputs is only as good as the promise about them.

---

## 2. The source

The program, sidecar and data are lab 00's ([`handouts/fir.sel`](handouts/fir.sel), [`fir.json`](handouts/fir.json)). The module is lab 00's `fir8.v`. Its last wire is

```verilog
  wire signed [11:0] n_y = q_17;
```

and the two faults replace that line:

```verilog
  wire signed [11:0] n_y = (in_x == 12'sd777) ? q_17 + 12'sd1 : q_17;
  wire signed [11:0] n_y = (in_x == 12'sd777 && d_x_1 == 12'sd777) ? q_17 + 12'sd1 : q_17;
```

```math
\text{simulation:}\quad \mathrm{out}_{\mathrm{Verilog}}(x)=\mathrm{out}_{\mathrm{ref}}(x)\ \ \text{for the } x \text{ tried};\qquad \text{proof:}\quad \forall\, s,\,x:\ \ \mathrm{next}_{\mathrm{Verilog}}(s,x)=\mathrm{next}_{\mathrm{graph}}(s,x)
```

Things to know before class:

- **`sel2rtl build --prove`** adds two checks to the build, each a proof and not a run.
- **The first: the Verilog is the compiled graph.** yosys, a synthesis tool, reads the Verilog file and writes out what it takes the circuit to be: for a state of the registers `s` and an input `x`, the next state. sel2rtl writes out the same thing from the compiler's own description. z3, a solver, is asked whether any `s` and `x` exist for which the two differ. If none can exist: proved.
- **The second: no overflow.** Given a range each input is promised to stay in (`formal.bounds` in the sidecar), no value in the circuit ever leaves the 12-bit word, for any stream in that range, of any length.
- **The word** holds values from -2 to just under 2, in steps of 1/1024. The input word 777 is the value 0.759.
- **Side by side** is lab 00's check: the edited and the unedited module, fed the same random words, compared on every clock.

---

## 3. Measured results

Produced by the driver in section 9.

What `sel2rtl build --prove` prints after the lines of lab 00 ([`handouts/build_prove.txt`](handouts/build_prove.txt)):

```text
  Icarus Verilog version 13.0 (v13_0): the Verilog and the integer reference agree on every bit of 301 steps
  no overflow: proved for every stream inside the sidecar's bounds, of any length (headroom 0 bits)
  the Verilog is the compiled graph, for every state and input: proved (yosys and z3)
```

**The two faults.** The first table of section 1. The lab's stream does not contain the word 777 (the driver checks). In the side-by-side run on a million random clocks, the first fault first shows at clock 3613, and at 228 clocks in all. The second never shows. For both, the proof's answer is, in full ([`handouts/proofs.txt`](handouts/proofs.txt)):

```text
FAILED: sat
```

**Lab 00's 68 faults,** each run through the generated testbench and through the proof: the second table of section 1.

**No overflow,** for five promises. What the tool says for 1.7 and for 2:

```text
no overflow: not proved. the interval of 'y' never closes under abs-sum (interval) reasoning -- either the register can truly drift under an adversarial in-range stream (a learner's weights, an integrator), or bounding it needs an invariant that carries correlations between registers, which intervals cannot; ...
no overflow: refused. the declared bound of 'x' does not fit Q2.10: the word holds [-2.0, 1.9990234375] -- the proof would cover the wrapped values, not the program (F106)
```

**A stream that goes to 1.7.** The lab's stream with twelve samples set to 1.7. sel's float answer peaks at 2.023. The hardware's output goes to -1.976. Asked to build on this stream, sel2rtl prints:

```text
fir8: REFUSED. the fixed-point 'y' drifts 4 from the float run of the same graph (bound 0.02); refusing the build
```

---

## 4. Setup

**Instructor machine**

    pip install sel2rtl sellab
    brew install icarus-verilog yosys node    # or your system's packages
    npm install @owaveform/kernel @owaveform/grammar
    python3 lab03_proof.py lab03_out

Run the last two lines from the same folder, or name the folder that holds `node_modules` in `OWAVEFORM_FROM`. The driver takes about a minute, most of it the two million-clock runs. It checks every result against pinned values. If it fails, update this document before teaching.

**Students** need the handouts: `fir.sel`, `fir.json`, `build_prove.txt`, `proofs.txt`, lab 00's `fir8.v`, and the figures in [`handouts/`](handouts/).

**Laptop variant.** With sel2rtl, Icarus Verilog and yosys installed, from this folder:

```sh
sel2rtl build handouts/fir.sel --prove
```

Students then copy `handouts/fir.json`, change the two numbers under `formal.bounds`, and build again with `--sidecar`.

[`handouts/proof_runs.npz`](handouts/proof_runs.npz) holds what the figures draw: for each fault, how many differing clocks the side-by-side run had found after a given number of random clocks (`tried`, `found_one`, `found_two`); and, for steps 80 to 139 of the stream that goes to 1.7, sel's float answer and the hardware's output (`exact`, `hardware`). The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: a fault the stream cannot provoke

Recap in one line each. Lab 00: a pass is about one stream. Lab 01: a second simulator checks the reading of the Verilog.

Show the first fault. One line of the module is changed so that the output is one LSB too high whenever the input word is exactly 777. Students predict what the generated testbench says.

It passes, in both simulators. The lab's stream has 271 different input words and 777 is not one of them.

Two simulators agree, and the module is wrong. Their agreement was about 301 inputs.

Ask how to find such a fault without knowing where it is.

### 15 to 35: random inputs

The usual answer: more inputs, chosen at random. Lab 00's side-by-side check: both modules, the same random words, compared on every clock.

Students estimate. A 12-bit word takes 4096 values. How many clocks until 777 turns up?

About 4096, on average. In 5000 clocks the driver sees it once, at clock 3613. In a million: 228 times, where `1,000,000 / 4096 = 244` are expected.

So random inputs find this fault, with some luck in 5000 clocks and with certainty in a million. Show [`handouts/random_finds.png`](handouts/random_finds.png), blue curve:

<img src="handouts/random_finds.png" width="560" alt="Clocks at which the outputs differed, against random clocks tried on a logarithmic axis from 100 to a million. For the fault on one input word the count is zero until about 3600 clocks, then one, climbing to 228 at a million. For the fault on the same word twice running the count is zero throughout">

Now the second fault: the output is wrong only when the input is 777 on two clocks running. Students estimate again. `4096 x 4096`: once in 16.8 million clocks. In a million clocks the chance of seeing it at all is about 6%.

The driver's million clocks: nothing. The orange line.

Ask how many clocks would make us confident. A hundred million would probably find this one. And a fault that needs three words in a row? Sixty-nine billion. Random testing finds what is common.

### 35 to 55: asking about every input

There is another kind of check. Go back to what the build said with `--prove`:

> the Verilog is the compiled graph, for every state and input: proved

How can a tool say "every"? Not by trying them. The filter has 8 registers of 12 bits and a 12-bit input: `2^108` combinations.

It reasons about the circuit as a formula. For this module, one clock is a fixed calculation: from the eight registers and the input, the next eight registers. yosys reads the Verilog and writes that calculation down. sel2rtl writes down the calculation the compiler meant. The solver is asked one question: is there any state and input for which the two give different results? It answers yes, with an example; or no, having shown that none can exist; or it gives up.

For the second fault, the answer is yes, in a fraction of a second. What it needs, 777 in the first delay register and 777 at the input, holds for one combination in 16.8 million, and the solver is not slowed by that, because it is working from the formula and not sampling.

Then the whole of lab 00's list. Show the second table of section 1.

- The testbench caught 50. The proof rejects all 50.
- The testbench missed 18. The proof rejects 8 of them, and proves the other 10 are the same circuit.
- Nothing the testbench caught is called the same by the proof.

The 8 are the reset values, including the seven that never change the output. The proof compares the registers, not the output, so it is stricter than any testbench could be. And it gives the 10 harmless edits a verdict no simulation could: not "no difference found" but "no difference exists".

### 55 to 65: what the proof did not say

Read the proof's answer for the faults again: `FAILED: sat`. That is all. It says a state and input exist where the two differ. It does not say which.

So a student who got this answer on their own edit would know the module is wrong and would not know where to look. The solver had the example; this tool does not print it. Lab 04 is about finding where.

And read its claim for what it covers:

> for every register state and every input value, the emitted Verilog (as yosys reads it) and the op graph compute the same next state

Three limits, each in those words.

- **"as yosys reads it."** A third reader of the Verilog, after Icarus Verilog and owaveform. If yosys misreads a construct, the proof is about the misreading.
- **"the op graph."** The compiler's description, not the program. That the description computes what the program says was checked on one stream, by the float comparison.
- **"the same next state."** One clock, from any state. For this kind of module that is the whole machine.

### 65 to 80: a proof with a promise in it

The second proof: no value ever leaves the word. This one needs to be told something: how big the input can be. The sidecar says `"x": [-1.0, 1.0]`.

Students work out the worst case by hand. The taps as built sum to `1219/1024 = 1.19`, all positive. An input held at 1 gives an output of 1.19. The word holds up to just under 2. Safe: proved.

Change the promise. Show the third table of section 1.

- **Within 1.5:** `1.5 x 1.19 = 1.79`. Proved.
- **Within 1.7:** `1.7 x 1.19 = 2.02`. Not proved.
- **Within 2:** refused. An input of 2 does not fit in the word at all.
- **No promise:** not checked.

Look at what "not proved" says: either the register can truly leave the word, or the method cannot tell. It does not claim an overflow. It reports that it could not rule one out.

Here we can settle it by hand: hold the input at 1.7. Show [`handouts/leaves_the_word.png`](handouts/leaves_the_word.png):

<img src="handouts/leaves_the_word.png" width="560" alt="Output against step 80 to 139 for an input held at 1.7 from step 100 to 111, with dashed lines at the limits of the word, just under 2 and minus 2. The float answer rises smoothly to a flat top at 2.02, just above the upper limit. The hardware follows it up to the limit, then jumps to minus 1.98 for five steps, and rejoins the float answer on the way down">

The float answer reaches 2.023. The hardware's output jumps to -1.976: the value wrapped round. For five clocks the filter's output has the wrong sign.

So for 1.7 the true answer was "it can overflow". The proof said "not proved", which was honest and less than the whole truth. And the lab's stream, which stays within 1, passed every simulation in this course. Nothing in a simulation on that stream could have said what happens at 1.7.

The promise is part of the proof. "No overflow: proved" means: if the input keeps to the range written in the sidecar. Whether it does is a fact about the world outside the chip.

### 80 to 90: exit ticket

Students answer on paper:

1. Two simulators and a million random inputs passed the second fault. What did they establish?
2. Name the three answers a proof attempt can give, and which of them "not proved" was here.
3. The build says `no overflow: proved`. What must be true of the system the chip goes into for that to mean anything?

Expected: that the module is right on the inputs tried, none of which had 777 twice running. Proved, refuted, not decided; "not proved" was the third, and it took a hand-made stream to show the overflow was real. Its input must stay within the range the sidecar promises, here 1.

---

## 6. What students hand back

One page, using the tables in sections 1 and 3, both figures and `proofs.txt`.

1. For each of the two faults, state what the testbench, the second simulator, random inputs and the proof said, and estimate how many random clocks would be needed to find it.
2. From the second table, say what the proof adds to the testbench in each of the four cells.
3. Quote the proof's claim and name three things it does not cover.
4. For promises of 1.5 and 1.7, do the worst-case arithmetic and compare with the tool's answers.
5. From `leaves_the_word.png`, describe what the hardware does, and say why no simulation on the lab's stream could have shown it.

**Grading.** For question 1: about 4096 and about 16.8 million. For question 2: confirms the 50; nothing in the second cell; catches 8 the testbench cannot see; settles that 10 are harmless. For question 3: yosys's reading and not the Verilog itself; the compiler's description and not the program; and, for the overflow proof, only streams inside the promise. For question 4: 1.79 and 2.02 against a limit of 2. A student who writes that the proof makes simulation unnecessary has missed the lab: the proof is about one step of the pipeline, and the float check on a stream is what ties that pipeline to the program.

---

## 7. Instructor notes

- **The proof rejects the faults in well under a second.** While exploring I timed 0.03 seconds for each. The driver does not time them.
- **`FAILED: sat` with no example** is how sel2rtl's equivalence check reports today. z3 has a model at that point and the tool does not print it. I think it should, and will propose that in sel2rtl. Until then a failed equivalence proof says that, and not where.
- **The report file's word for "not proved" is `unprovable`.** The line the tool prints says "not proved". The guide uses the printed word.
- **"Not proved" at 1.7 came from interval reasoning,** which adds up worst cases. Here the worst case is real, because every tap is positive and an input held at the bound reaches it. For a filter with taps of both signs the same answer could be a false alarm. That is why the tool words it as it does.
- **The proof at 1.5 says headroom 0 bits.** `1.79` is within the word, with less than a factor of two to spare.
- **The wrapped output** is the module of lab 00, unedited, run by the driver on the stream that goes to 1.7; sel2rtl refuses to build on that stream because the fixed-point run is 4 away from the float run. Both are in `proofs.txt`.
- **The three limits in section 5** are read off the tool's own statement of its claim. sel2rtl's `equiv.py` also notes that the clock edge is checked on the text, because yosys's description does not distinguish edges; that is why lab 00's falling-edge fault is rejected.
- **Sixty-nine billion** is `4096^3`.
- **Random words** come from Icarus Verilog's `$random`, the same sequence each run.
- **Identical on both sel versions.**

---

## 8. Checklist

- [ ] The driver runs and prints `both rare faults, the 68 of lab 00 and 5 promises match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `fir.sel`, `fir.json`, `build_prove.txt`, `proofs.txt`, and the figures in `handouts/`.
- [ ] Students have estimated the clocks needed for each fault before `random_finds.png` is shown.

---

## 9. The driver

[`lab03_proof.py`](lab03_proof.py). It needs sel2rtl, Icarus Verilog, yosys, Node, owaveform's packages and numpy. It reads `handouts/`, imports lab 00's driver for the fault list and its helpers, and uses lab 01's `run_owaveform.mjs`. It writes what `sel2rtl build --prove` printed, what each proof and refusal said, `proof_runs.npz`, and a `summary.md` holding the first and third tables of section 1.
