# Verifying hardware, lab 02: the reference is not the truth

## A hand-written module, a tolerance, and what the tolerance lets in

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in electrical engineering, computer engineering or computer science.
**Prerequisites:** [lab 00](../lab00-one-pass/README.md). Rounding and truncation of fixed-point products, from the fixed-point course.
**Tested against:** sel2rtl 0.5.3 at commit `2b8e020`; sel at commit `b264961` and at `49f054a`, with identical output on both; Icarus Verilog 13.0; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

When the Verilog is written by hand, the program can still say what it should compute: `sel2rtl golden` builds the program as a reference and compares the hand-written module with it, word for word. Bit for bit, a correct hand-written filter fails: it differs from the reference at 157 of 301 steps, by up to 2 LSB. It is not wrong. It rounds once where the compiler rounds eight times, and it is closer to the real answer than the reference is: 1.63 LSB from sel's float result at worst, against the reference's 2.64. So the comparison needs a tolerance. A tolerance of 2 LSB accepts it. On a quieter input, the same tolerance also accepts a module with a mistyped tap.

Students see this with **one program** and four hand-written modules.

### Four modules against the reference

| Module | Worst difference from the reference, the lab's stream (LSB) | On the quiet stream (LSB) | Worst distance from sel's float answer (LSB) |
|---|---:|---:|---:|
| the reference itself | 0 | 0 | 2.64 |
| `round_once.v`: rounds once, at the end | 2 | 2 | 1.63 |
| `truncate.v`: does not round | 3 | 3 | 2.24 |
| `typo.v`: one tap is 145, not 154 | 10 | 2 | 8.89 |
| `one_late.v`: answers a clock late | 316 | 20 | not measured |

### What each tolerance accepts

| Tolerance | On the lab's stream | On the quiet stream |
|---:|---|---|
| 0 LSB | none | none |
| 2 LSB | `round_once` | `round_once`, `typo` |
| 4 LSB | `round_once`, `truncate` | `round_once`, `truncate`, `typo` |

### Teaching objective in one sentence

Students should leave able to say what a reference is and is not, to choose a tolerance from how two correct implementations differ, to say what a tolerance of that size can hide, and to keep apart the two distances a golden check reports.

---

## 2. The source

The program is `fir.sel` from lab 00, with the same sidecar and data. The first hand-written module, [`handouts/round_once.v`](handouts/round_once.v):

```verilog
module my_fir (input clk, input rst, input signed [11:0] din, output reg signed [11:0] dout);
  reg signed [11:0] z1, z2, z3, z4, z5, z6, z7;
  wire signed [25:0] acc = 82 * din + 154 * z1 + 225 * z2 + 266 * z3
                         + 225 * z4 + 154 * z5 + 82 * z6 + 31 * z7;
  wire signed [25:0] rounded = acc + 26'sd512;
  always @(posedge clk) begin
    if (rst) begin
      dout <= 0; z1 <= 0; z2 <= 0; z3 <= 0; z4 <= 0; z5 <= 0; z6 <= 0; z7 <= 0;
    end else begin
      dout <= rounded >>> 10;
      z1 <= din; z2 <= z1; z3 <= z2; z4 <= z3; z5 <= z4; z6 <= z5; z7 <= z6;
    end
  end
endmodule
```

```math
y_t=\sum_{i=0}^{7} h_i\,x_{t-1-i}:\qquad \text{the compiler builds}\ \ \sum_i \mathrm{round}\big(h_i\,x_{t-1-i}\big),\qquad \text{this module builds}\ \ \mathrm{round}\Big(\sum_i h_i\,x_{t-1-i}\Big)
```

The other three differ from it in one place each:

- [`truncate.v`](handouts/truncate.v): the line that adds 512 is gone, so the shift truncates.
- [`typo.v`](handouts/typo.v): the second tap is `145`. It should be `154`.
- [`one_late.v`](handouts/one_late.v): the result passes through one more register, `hold`, before it reaches `dout`.

Things to know before class:

- **The same filter, built differently.** The compiler's module (lab 00's `fir8.v`) rounds each of the eight products to 12 bits and then adds. `round_once.v` adds the eight products at full width and rounds the sum.
- **`sel2rtl golden`** builds the program exactly as `sel2rtl build` does, takes the resulting integer arithmetic as the reference, runs the named module on the same samples in Icarus Verilog, and compares outputs at every step.
- **`--tolerance N`** accepts an output within `N` LSB of the reference. The default is 0: bit for bit.
- **`--latency N`** tells the bench the module answers `N` clocks later than the reference.
- **`--port x=din --port y=dout`** name the module's ports for the stream and the output.
- **An LSB** here is 1/1024.

---

## 3. Measured results

Produced by the driver in section 9. What `sel2rtl golden` printed in each case is in [`handouts/golden.txt`](handouts/golden.txt).

For `round_once.v` on the lab's stream, bit for bit:

```text
fir8: the reference is fir.sel in Q2.10, 301 steps; it is within 0.00257 of SEL's own float answer
  wrote out/fir8_golden_tb.v, out/fir8_in_x.hex, out/fir8_want_y.hex
  my_fir must give y within 0 LSB (0), 0 clock(s) late
  Icarus Verilog version 13.0 (v13_0): my_fir does NOT agree. 157 mismatches in 301 steps, worst difference 2 LSB
    MISMATCH y at step 2: got -218 want -219
    MISMATCH y at step 4: got -232 want -233
    MISMATCH y at step 8: got -236 want -237
    MISMATCH y at step 10: got -304 want -305
```

The two tables of section 1 are the driver's. "The quiet stream" is the lab's stream and target divided by 16, as in lab 00. The distance from sel's float answer is measured by the driver, which runs each module in the build's own testbench and compares its output with the float run that `sel2rtl build` saves.

`one_late.v`, with `--tolerance 2 --latency 1`: accepted, worst difference 2 LSB.

---

## 4. Setup

**Instructor machine**

    pip install sel2rtl sellab
    brew install icarus-verilog               # or your system's package
    python3 lab02_golden.py lab02_out

The driver takes about a minute. It checks every number against pinned values. If it fails, update this document before teaching.

**Students** need the handouts: `fir.sel`, the four modules, `golden.txt`, and the figures in [`handouts/`](handouts/).

**Laptop variant.** With sel2rtl and Icarus Verilog installed, from this folder:

```sh
sel2rtl golden handouts/fir.sel --dut handouts/round_once.v --top my_fir --port x=din --port y=dout
sel2rtl golden handouts/fir.sel --dut handouts/round_once.v --top my_fir --port x=din --port y=dout --tolerance 2
sel2rtl golden handouts/fir.sel --dut handouts/one_late.v --top my_fir --port x=din --port y=dout --tolerance 2 --latency 1
```

[`handouts/golden_runs.npz`](handouts/golden_runs.npz) holds what the figures draw, in LSBs at each step: the reference minus sel's float answer and `round_once.v` minus the float answer, on the lab's stream (`reference_from_float`, `round_once_from_float`); and `typo.v` minus the reference on each stream (`typo_from_reference_loud`, `typo_from_reference_quiet`). The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: the program as the reference

Set the scene. A colleague has written the filter by hand, as `round_once.v`. Students read it against the program: eight taps, seven delays, a sum, a rounding, a shift. It looks right.

How would you check it? Not with lab 00's testbench as it stands: that was generated for the compiler's module, with its port names. `sel2rtl golden` does the equivalent: the program supplies the expected words, and the hand-written module is run against them.

Run it, bit for bit: `does NOT agree. 157 mismatches in 301 steps, worst difference 2 LSB`.

Take a vote: is the colleague's module wrong?

### 15 to 35: which one is right?

Look at the first mismatch: `got -218 want -219`. One LSB. And never more than two.

Students compare how the two modules compute. The compiler's rounds each product, then adds: eight roundings, each off by up to half an LSB. The colleague's adds exact products and rounds once.

Which is closer to the real sum? There is a way to find out: sel's float answer, which neither module has rounded. The driver measured both against it. Show [`handouts/closer_than_the_reference.png`](handouts/closer_than_the_reference.png):

<img src="handouts/closer_than_the_reference.png" width="760" alt="Two panels of output minus sel's float answer, in LSBs, against step 0 to 300. The compiler's reference scatters between about minus 2.4 and plus 2.6. round_once.v, written by hand, scatters in a narrower band, between about minus 1.5 and plus 1.6">

The reference is up to 2.64 LSB from the float answer. The hand-written module is up to 1.63. The module that failed the check is the more accurate of the two.

So the reference is not the truth. It is one fixed-point filter that was checked against the truth and found close enough (0.00257, inside the 0.02 the sidecar allows). A different, equally honest filter need not match it bit for bit.

A sentence for students:

> "Does not agree with the reference" told me the two differ. It did not tell me which one is wrong, or that either is.

### 35 to 50: a tolerance

The check needs slack. How much? Enough for two correct roundings of the same sum to differ: here, 2 LSB.

`--tolerance 2`: `round_once.v` is accepted.

Now the second module, `truncate.v`: no rounding at all. Worst difference 3 LSB; refused at tolerance 2, accepted at 4. Is it wrong? Students look at the float column: 2.24 LSB, still closer than the reference. It is a legitimate, slightly biased filter, and where to draw the line is a decision about the design. The tool does not make it.

Third: `one_late.v`. Worst difference 316 LSB. Students find the extra register. Everything is right and one clock late. `--latency 1 --tolerance 2`: accepted, worst difference 2.

So two dials, each for a way a correct module may differ from the reference: by rounding, and by timing.

### 50 to 70: what the tolerance lets in

Fourth module: `typo.v`. Students find the mistake by reading: `145` where the tap is `154`.

On the lab's stream: worst difference 10 LSB. Refused at tolerance 2 and at 4. Good.

Now the quiet stream, one sixteenth as loud. Worst difference: 2 LSB. At tolerance 2, **accepted**.

Show [`handouts/typo_two_streams.png`](handouts/typo_two_streams.png):

<img src="handouts/typo_two_streams.png" width="760" alt="typo.v's output minus the reference, in LSBs, against step, with dashed lines at plus and minus 2 LSB. On the lab's stream it swings between minus 10 and plus 10, far outside the dashed lines. On the stream one sixteenth as loud it stays between minus 2 and plus 2, touching the dashed lines and never crossing them">

The error from the wrong tap is 9/1024 of the input. At full scale that is 9 LSB. At a sixteenth of full scale it is half an LSB, and it disappears into the slack that was put there for rounding.

Fill in the second table of section 1 together. At tolerance 2 on the quiet stream, the module with the typo passes and the honest truncating module is refused.

Ask what would fix this. Not a tighter tolerance: zero rejects correct modules. A louder stream. The tolerance is in LSBs and a wrong constant's effect scales with the signal, so the test is strongest where the signal is largest. This is lab 00's lesson from the other side.

### 70 to 80: two distances

Read the first line of the tool's output again: the reference "is within 0.00257 of SEL's own float answer". And the last: the module is within so many LSB of the reference.

Two distances. Add them: an accepted module is within `0.00257 + 2/1024 = 0.0045` of the mathematics, on this stream. That sum is all the check claims. It can be pessimistic: `round_once.v` is in fact within 0.0016.

And it is a statement about 301 steps of one stream. The proofs of the next lab are about the compiler's module, and say nothing about one written by hand.

### 80 to 90: exit ticket

Students answer on paper:

1. `round_once.v` failed the bit-for-bit check. Was it wrong? Give the two numbers that settle it.
2. How would you choose a tolerance for a hand-written module?
3. At tolerance 2 on the quiet stream, a module with a wrong tap passed. Why, and what would you change?

Expected: no; 1.63 LSB from the float answer against the reference's 2.64. From how far two correct implementations can differ (here 2 LSB between rounding once and rounding each product), not from what makes the check pass. The wrong tap's effect is 9/1024 of the signal, under an LSB when the signal is small; test with a stream that reaches full scale.

---

## 6. What students hand back

One page, using the tables in sections 1 and 3, both figures and `golden.txt`.

1. State the worst difference of each module from the reference on the lab's stream, and which a tolerance of 0, 2 and 4 accepts.
2. Explain, from how each is built, why `round_once.v` and the reference differ, and by how much they can.
3. State which is closer to sel's float answer, with numbers, and what that says about the word "reference".
4. Explain why `typo.v` passes at tolerance 2 on the quiet stream, with the arithmetic.
5. State the two distances `sel2rtl golden` reports and what their sum bounds.

**Grading.** For question 2: eight roundings against one; each rounding is off by up to half an LSB, and the measured worst difference is 2. For question 3: `round_once.v`, 1.63 against 2.64; the reference is a checked implementation, not the definition. For question 4: `(154 - 145)/1024` of the input, about 0.55 LSB at one sixteenth of full scale, plus the rounding differences already present. For question 5: module to reference, reference to float; their sum bounds module to float, on this stream. A student who sets the tolerance to whatever makes their module pass has missed the lab.

---

## 7. Instructor notes

- **"Closer to the float answer" is measured on one stream.** That rounding once is more accurate than rounding eight times is also what one would expect in general; I measured it here and did not prove it.
- **The compiler rounds each product** because it keeps every signal in the 12-bit word. A wider internal sum, as in `round_once.v`, costs adder width. The fixed-point course is where that trade is discussed.
- **`truncate.v` at 2.24 LSB** is closer to the float answer than the reference at 2.64 on this stream, which surprised me. I did not look into why.
- **The typo's 2 LSB on the quiet stream** is the sum of its own effect, about half an LSB, and the rounding difference `round_once.v` already has. The figure's right panel touches plus and minus 2 and does not cross.
- **`one_late.v` is not measured against the float answer** by the driver; with `--latency 1` it is within 2 LSB of the reference.
- **An output with an unknown bit** counts as a mismatch at any tolerance, so a module with no reset fails. sel2rtl's own guide, `docs/golden_model.md`, says so; I did not test it here.
- **The driver's own run of each module** (in the build's testbench, with the instance line rewired) is asserted to give the same worst difference as `sel2rtl golden` reports.
- **Identical on both sel versions.**

---

## 8. Checklist

- [ ] The driver runs and prints `all 4 modules match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `fir.sel`, the four modules, `golden.txt`, and the figures in `handouts/`.
- [ ] Students have voted on whether `round_once.v` is wrong before the float comparison is shown.

---

## 9. The driver

[`lab02_golden.py`](lab02_golden.py). It needs sel2rtl, Icarus Verilog and numpy, and reads `handouts/`. It holds each module to the program on two streams at three tolerances, runs each module itself to measure its distance from sel's float answer, and writes what `sel2rtl golden` printed, `golden_runs.npz`, and a `summary.md` holding the first table of section 1.
