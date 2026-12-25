# Verifying hardware, lab 01: two answers to one file

## When two simulators disagree, the testbench is usually what is wrong

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in electrical engineering, computer engineering or computer science.
**Prerequisites:** [lab 00](../lab00-one-pass/README.md). Blocking and non-blocking assignment in Verilog, at the level of having seen both.
**Tested against:** Icarus Verilog 13.0; owaveform 0.2.0 (the packages on npm) on Node 25.7.0; sel2rtl 0.5.3 at commit `2b8e020`; sel at commit `b264961` and at `49f054a`, with identical output on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

A simulator is a program that reads Verilog and decides what it means. Where the language leaves a choice open, each simulator makes one. So a testbench that passes in one simulator has shown that the design is right, or that the testbench leans on that simulator's choice, and from one run there is no telling which. A second simulator tells. On a register with a hand-written testbench, Icarus Verilog reports 5 errors and owaveform reports none: same two files. On a counter, Icarus Verilog counts 7 edges, and counts 6 when told the file is SystemVerilog. In both cases the design is fine and the testbench has one line that the language does not pin down. Repair the line and every run agrees. On the filter of lab 00, whose testbench was generated, the three runs print the same 302 lines, and Icarus and owaveform give the same verdict, line for line, on all 68 planted faults.

Students see this with **two small modules**, two testbenches each, and three ways of running them.

### Four hand-written pairs, three runs

| Files | Icarus Verilog | Icarus Verilog, `-g2012` | owaveform |
|---|---|---|---|
| register, input changed on the clock edge | FAIL, 5 errors | FAIL, 5 errors | OK |
| register, the one line repaired | OK | OK | OK |
| counter, clock starts high | FAIL, counted 7 | OK, counted 6 | FAIL, counted 7 |
| counter, clock starts low | OK | OK | OK |

### The generated pair

| | Result |
|---|---|
| filter and generated testbench, output printed at every step | 302 lines, the same from all three runs |
| the same testbench on 68 planted faults, Icarus against owaveform | the same verdict on 68; the same output, line for line, on 68 |

### Teaching objective in one sentence

Students should leave able to say what a second simulator adds, to recognise two ways a testbench can lean on one simulator's choices, to repair each, and to say why agreement between simulators is evidence and not proof.

---

## 2. The source

Two small designs, each with a testbench written by hand, all in [`handouts/`](handouts/).

**A register** ([`register.v`](handouts/register.v)) and its testbench ([`register_tb.v`](handouts/register_tb.v)):

```verilog
module register (input clk, input [7:0] d, output reg [7:0] q);
  always @(posedge clk) q <= d;
endmodule

module tb;
  reg clk = 0;
  reg [7:0] d = 0;
  wire [7:0] q;
  integer errors = 0;
  register dut (clk, d, q);
  always #5 clk = ~clk;
  always @(posedge clk) d = d + 1;
  always @(negedge clk) begin
    $display("TRACE %0d %0d", d, q);
    if (d > 1 && q !== d - 8'd1) errors = errors + 1;
    if (d == 12) begin
      if (errors == 0) $display("REGISTER OK: q is one clock behind d");
      else $display("REGISTER FAIL: %0d errors", errors);
      $finish;
    end
  end
endmodule
```

[`register_tb_fixed.v`](handouts/register_tb_fixed.v) differs in one character: `d <= d + 1`.

**A counter** ([`counter.v`](handouts/counter.v)) and its testbench ([`counter_tb.v`](handouts/counter_tb.v)):

```verilog
module counter (input clk, output reg [3:0] n);
  initial n = 0;
  always @(posedge clk) n <= n + 1'b1;
endmodule

module tb;
  reg clk = 1;
  wire [3:0] n;
  counter dut (clk, n);
  always #5 clk = ~clk;
  always #1 if ($time <= 64) $display("TRACE %0d %0d", $time, n);
  initial begin
    #62;
    if (n == 6) $display("COUNTER OK: 6 rising edges by time 62");
    else $display("COUNTER FAIL: counted %0d, want 6", n);
    $finish;
  end
endmodule
```

[`counter_tb_low.v`](handouts/counter_tb_low.v) differs in one character: `reg clk = 0`.

The third design is the filter of lab 00, built again from `fir.sel`, with the testbench sel2rtl generates.

Things to know before class:

- **The register** copies `d` to `q` on each rising clock edge. In hardware `q` is whatever `d` was just before the edge: one clock behind an input that changes every clock.
- **Its testbench** adds 1 to `d` on each rising edge, and on each falling edge checks that `q` is `d - 1`.
- **Blocking and non-blocking.** `d = d + 1` changes `d` at once. `d <= d + 1` works out the new value now and installs it after every block waiting on this edge has run.
- **The counter** adds 1 on each rising edge. Its testbench starts the clock high, so the clock falls at 5 and rises at 10, 20, 30, 40, 50 and 60: six rising edges by time 62.
- **Three runs.** Icarus Verilog as it comes; Icarus Verilog with `-g2012`, which tells it to read the file as SystemVerilog 2012; and owaveform, a simulator written separately, in TypeScript.
- **`TRACE` lines** print values as the simulation goes, for the figures.

---

## 3. Measured results

Produced by the driver in section 9. What each run printed is in [`handouts/runs.txt`](handouts/runs.txt).

| Files | Icarus Verilog | Icarus Verilog, `-g2012` | owaveform |
|---|---|---|---|
| `register.v` + `register_tb.v` | `REGISTER FAIL: 5 errors` | `REGISTER FAIL: 5 errors` | `REGISTER OK: q is one clock behind d` |
| `register.v` + `register_tb_fixed.v` | `REGISTER OK` | `REGISTER OK` | `REGISTER OK` |
| `counter.v` + `counter_tb.v` | `COUNTER FAIL: counted 7, want 6` | `COUNTER OK: 6 rising edges by time 62` | `COUNTER FAIL: counted 7, want 6` |
| `counter.v` + `counter_tb_low.v` | `COUNTER OK` | `COUNTER OK` | `COUNTER OK` |

**The register, edge by edge,** with the unrepaired testbench. On each falling edge:

| `d` | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `q` in Icarus Verilog | 1 | 1 | 3 | 3 | 5 | 5 | 7 | 7 | 9 | 9 | 11 | 11 |
| `q` in owaveform | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |

**The counter,** clock starting high: in Icarus Verilog and in owaveform it reads 1 from time 1 on, before any rising edge. With `-g2012` it reads 0 until time 10.

**The generated pair.** With the testbench changed to print the output at every step, each run prints 302 lines (301 steps and the verdict), and the three sets of lines are the same. On each of lab 00's 68 planted faults, Icarus Verilog and owaveform print the same lines, mismatches included; 50 fail and 18 pass in both.

---

## 4. Setup

**Instructor machine**

    pip install sel2rtl sellab
    brew install icarus-verilog node          # or your system's packages
    npm install @owaveform/kernel @owaveform/grammar
    python3 lab01_two_simulators.py lab01_out

Run the last two lines from the same folder, or name the folder that holds `node_modules` in `OWAVEFORM_FROM`. The driver takes about 30 seconds and prints the tool versions it found. It checks every verdict against pinned values. If it fails, update this document before teaching: a new release of either simulator can change the first and third rows of the table, and that would itself be worth showing the class.

**Students** need the handouts: the six Verilog files, `runs.txt`, and the figures in [`handouts/`](handouts/).

**Laptop variant.** From `handouts/`, with Icarus Verilog, Node and owaveform's packages installed:

```sh
iverilog -o a.vvp register.v register_tb.v && vvp a.vvp
iverilog -g2012 -o a.vvp counter.v counter_tb.v && vvp a.vvp
node ../run_owaveform.mjs register.v register_tb.v
```

With no installation, owaveform also runs in a browser: paste a module and its testbench into the page linked from [owaveform's README](https://github.com/tjamescouch/owaveform) and press RUN.

[`handouts/two_simulators_runs.npz`](handouts/two_simulators_runs.npz) holds what the figures draw: for the unrepaired register, `d` and `q` on each falling edge in Icarus Verilog and in owaveform (`d`, `q_icarus`, `q_owaveform`); for the counter with the clock starting high, its value at each time unit as Icarus Verilog runs it, and with `-g2012` (`n_default`, `n_2012`). The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: a simulator is a reader

Lab 00's pass came from Icarus Verilog. Ask: what is Icarus Verilog's part in that claim? It read the Verilog text and decided what it would do. If it reads some construct wrongly, or in a way a synthesis tool would not, the pass is about Icarus Verilog.

One answer is a second reader. Run the filter and its generated testbench in owaveform, a separate program. Print the output at every step in both.

302 lines each, the same. And lab 00's 68 faults: the two simulators agree on every one, down to which steps mismatch.

Ask what that agreement is evidence of. Two programs, written separately, took the same text to mean the same thing, on the unedited module and on 68 broken ones. An error in how one of them reads this kind of Verilog would have had to be made in the other too.

Then ask the harder question: do two simulators always agree?

### 15 to 40: a register that fails in one and passes in the other

Hand out `register.v` and `register_tb.v`. Students read both and predict the result: pass or fail.

Run it in Icarus Verilog: `REGISTER FAIL: 5 errors`. Run it in owaveform: `REGISTER OK`.

Give the class a few minutes with that. One design, one testbench, two verdicts. Which simulator is broken?

Show [`handouts/register_race.png`](handouts/register_race.png):

<img src="handouts/register_race.png" width="760" alt="Two panels, each plotting the input d and the register q against falling clock edge 1 to 12. d rises by one each edge in both. In Icarus Verilog q equals d on odd edges and stays put on even ones: 1, 1, 3, 3, 5, 5 and so on. In owaveform q is always one less than d: 0, 1, 2, 3 and so on">

In owaveform `q` is always one behind `d`. In Icarus Verilog it is level with `d` on one edge and one behind on the next.

Neither is broken. Find the line: `always @(posedge clk) d = d + 1`. The testbench changes `d` on the rising edge. The register reads `d` on the rising edge. Both blocks wait on the same event, and the language does not say which runs first. If the testbench runs first, the register sees the new `d`. If the register runs first, it sees the old one. Each simulator is free to choose, and to choose differently from one edge to the next.

So what the testbench was checking, "q is one behind d", was true or false according to an order nobody specified. The register was never in question.

The repair is one character: `d <= d + 1`. The new value is installed after every block waiting on this edge has run, so the register always sees the old one. Run `register_tb_fixed.v`: OK, OK, OK.

A sentence for students:

> If I had only run it in owaveform, I would have shipped a testbench with a race in it and a pass on the page.

And the other way round: a student who had only Icarus Verilog would have gone looking for a bug in a correct register.

### 40 to 60: a counter that counts seven

Hand out `counter.v` and `counter_tb.v`. Students count the rising edges by hand: 10, 20, 30, 40, 50, 60. Six.

Icarus Verilog: `counted 7`. owaveform: `counted 7`. Two simulators agree, and both say the testbench's expectation is wrong.

Now the same simulator with one flag: `iverilog -g2012`. `COUNTER OK: 6`.

Show [`handouts/counter_start.png`](handouts/counter_start.png):

<img src="handouts/counter_start.png" width="560" alt="The counter's value against time 0 to 62 for two runs, both staircases rising by one every 10 time units. Icarus Verilog as it comes, and owaveform 0.2.0, start at 1 and reach 7. Icarus Verilog with -g2012 starts at 0, steps to 1 at time 10, and reaches 6">

The extra count is there from the very start, before any edge the students counted.

Find the line: `reg clk = 1`. The clock is given its starting value in its declaration. Is the arrival of that 1 a rising edge? Under the older Verilog rules, as I read them, a declared starting value is an assignment made as the simulation begins, and a block already waiting on the clock may see it as an edge. Under SystemVerilog's rules the value is in place before anything runs, so there is no edge. The flag changes which rules Icarus Verilog applies.

So this time two simulators agreed and the answer still depended on something outside the design: which language the file is taken to be written in.

The repair: start the clock low. `counter_tb_low.v`: OK, OK, OK. A clock that starts low has no rising edge at time 0 under either reading.

### 60 to 75: why the generated testbench does not have these problems

Students open lab 00's `fir8_tb.v` again and look for the two hazards.

- **The clock starts low:** `reg clk = 0`.
- **Reset is held past the first rising edge:** `#12 rst = 0`. Whatever happens at time 0 happens under reset.
- **The input never changes on a rising edge.** It is read from a table at index `t`, and `t` changes on the falling edge, half a clock away from where the module reads it.
- **Outputs are compared on the falling edge,** when nothing in the module is changing.

Each of these is a rule a testbench writer can follow. The evidence that they work here is section 3: three runs, the same 302 lines.

Ask: is "the three runs agree" a proof that the generated testbench has no race? No. It is the absence of a disagreement, on the simulators tried.

### 75 to 90: exit ticket

Students answer on paper:

1. The register testbench failed in one simulator and passed in the other. What was wrong, and with what?
2. On the counter, two simulators agreed on 7. Why was that not the end of the matter?
3. You have one simulator and a passing testbench. Name two things you can do, short of getting a second simulator, to lower the chance that the pass depends on the simulator.

Expected: the testbench, not the register: it changed the input with a blocking assignment on the edge the register reads on, so the result depended on an order the language leaves open. Both followed the same reading of a declared starting value, and a different reading gave 6; agreement between two tools that make the same choice is not independent evidence. Drive inputs with non-blocking assignments or on the opposite edge; start the clock low and hold reset past the first edge; run the same simulator in a second language mode.

---

## 6. What students hand back

One page, using the tables in sections 1 and 3, both figures and `runs.txt`.

1. For the register, state what each simulator printed, name the line responsible, and say why both simulators are within their rights.
2. From `register_race.png`, describe what Icarus Verilog did on odd and even edges.
3. For the counter, state the three results and the one-character repair.
4. State what the agreement on the generated filter (302 lines; 68 faults) is evidence of, and one thing it is not evidence of.

**Grading.** For question 1: 5 errors against none; `d = d + 1` on the rising edge; the order of two blocks waiting on one event is not specified. For question 2: on odd edges `q` equals `d`, on even edges it is one behind. For question 3: 7, 6, 7; `reg clk = 0`. For question 4: that the two simulators read this Verilog the same way, on the good module and on 68 faulty ones; not that the module does what the program says (the float check's job), nor that it is right on other inputs. A student who concludes that one of the simulators is faulty has missed the lab.

---

## 7. Instructor notes

- **Other simulators, tried while exploring and not in the driver.** Verilator 5.054 reports `REGISTER FAIL: 11 errors` on the unrepaired register testbench: there `q` equals `d` on every edge. That is a third answer to the same two files, after 5 and 0. It reports OK on the repaired one, and OK on both counter testbenches. owaveform's main branch (after 0.2.0) reports OK on the counter with the clock starting high: it changed its reading of declared starting values in December 2026 to match Icarus Verilog's `-g2012`.
- **So the table's third row will change** when owaveform publishes its next release. The driver will then fail on its pins, and the guide's remark in section 4 applies.
- **What the two standards say about a declared starting value** is my reading, and I have not quoted them. Before asserting it to a class, check IEEE 1364-2005 and IEEE 1800 on variable declaration assignments. owaveform's `docs/SEMANTICS.md` records the choice it makes and why.
- **That Icarus Verilog alternates** on the register (level with `d`, then one behind) is what it printed. I did not investigate why, and it does not matter to the argument: the order is unspecified.
- **owaveform is tested against Icarus Verilog** by its own developers (a differential fuzzer). The two are separately written, and they are not strangers. Agreement between them is weaker evidence than agreement between two simulators with no shared history, and the counter shows a case where they agreed on a reading that a third run did not share.
- **The 68 faults** are lab 00's list, imported from its driver.
- **The generated testbench's four habits** in section 5 are read off the file. Nobody has proved that they exclude every race.
- **Identical on both sel versions.**

---

## 8. Checklist

- [ ] The driver runs and prints `all 4 hand-written pairs and the generated one match the pinned values`.
- [ ] The versions the driver prints are the ones in this guide's header; if not, rerun and update.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: the six Verilog files, `runs.txt`, and the figures in `handouts/`.
- [ ] Students have predicted pass or fail for the register before either run is shown.

---

## 9. The driver

[`lab01_two_simulators.py`](lab01_two_simulators.py), with [`run_owaveform.mjs`](run_owaveform.mjs), a twenty-line Node script that runs Verilog files in owaveform and prints what they print. The driver needs sel2rtl, Icarus Verilog, Node, owaveform's two packages and numpy; it reads `handouts/` and imports lab 00's driver for the fault list. It writes what every run printed, `two_simulators_runs.npz`, and a `summary.md` holding the first table of section 1.
