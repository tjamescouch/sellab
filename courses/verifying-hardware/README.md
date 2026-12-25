# Verifying Hardware

A laboratory course built on [sel2rtl](https://github.com/tjamescouch/sel2rtl) and [owaveform](https://github.com/tjamescouch/owaveform). The fixed-point course ended each lab with a build that passed. This course asks what a pass is made of: what was compared with what, on which inputs, by which tool, and what would have had to go wrong for the answer to be different.

**The one claim it teaches:** two simulators agreeing is evidence; one simulator passing is not.

**Audience:** advanced undergraduates or first-year graduate students in electrical engineering, computer engineering or computer science. Enough Verilog to read a module of wires and registers.

**Prerequisite:** [Fixed-Point Hardware with SEL](../fixed-point-hardware/README.md), whose builds these labs check.

**Tools:** sel2rtl, Icarus Verilog, yosys and z3 (z3 comes with sel2rtl), and from lab 01 on, Node and owaveform's packages. Each lab's guide lists the versions it was tested against.

## Labs

| Lab | Title | Length | Focus |
|---|---|---:|---|
| [Lab 00](lab00-one-pass/README.md) | Fifty of sixty-eight | 90 min | What a passing testbench compared; 68 planted faults, of which it catches 50; the 18 it misses sorted into harmless, unobservable and unobserved; a real fault that a quieter stream lets through (`fir.sel`) |
| [Lab 01](lab01-two-simulators/README.md) | Two answers to one file | 90 min | A register that fails in Icarus Verilog and passes in owaveform, a counter that counts 7 or 6 by a flag, the one line responsible in each testbench, and the generated testbench on which three runs and 68 planted faults agree |
| [Lab 02](lab02-golden/README.md) | The reference is not the truth | 90 min | A hand-written filter held to the program with `sel2rtl golden`: a correct module that fails bit for bit and is closer to the float answer than the reference, a tolerance chosen from how correct modules differ, and a mistyped tap that the same tolerance accepts on a quiet stream |
| [Lab 03](lab03-proof/README.md) | Every input | 90 min | A fault that the testbench, a second simulator and a million random inputs all pass, rejected at once by a proof; the testbench against the proof on lab 00's 68 faults; what the proof's claim covers; and a no-overflow proof whose answer follows the promise about the input (1.5 proved, 1.7 not, and a stream that wraps) |
| [Lab 04](lab04-first-wrong-wire/README.md) | The first wrong wire | 90 min | From a failing output back to the cause: every signal of a faulty module compared with a good one in owaveform, and one rule (wrong while its inputs are still right) that names the edited line in 49 of the 50 caught faults and the shared clock edge in the 50th; a wire wrong from step 0 that the testbench reports at step 74 |

## How the labs fit together

All five labs use one module: the eight-tap filter that `sel2rtl` builds from `fir.sel`, and the same 68 single-edit faults planted in it. Each lab asks a different checker about them.

- **Lab 00** asks the generated testbench. It catches 50. The rest of the course is about the other 18, and about what "catches" was worth.
- **Lab 01** asks a second simulator. Two simulators can disagree about a testbench that has a race in it; on the generated testbench they agree line for line on all 68. That settles how the Verilog is read. It adds nothing about inputs that were not tried.
- **Lab 02** takes away the generated module and holds a hand-written one to the program. The reference turns out to be one correct filter among several, and the tolerance that admits the others admits a wrong tap when the input is quiet.
- **Lab 03** asks a proof. It rejects a fault that a million random inputs miss, rejects 8 of the 18, and proves the other 10 harmless. Its second proof is only as good as the sidecar's promise about the input.
- **Lab 04** asks where. With a good module to compare with, the first signal that is wrong while its inputs are right is the edited line.

Three things recur. **50 of 68** is what one stream catches. **18** splits into **10** that are the same circuit and **8** that differ only in reset values. And **the quiet stream** lets a real fault through the testbench in lab 00 and a wrong tap through the tolerance in lab 02; lab 04 shows the mechanism, a wire that is wrong on every step and rounds to nothing until the output is large.

## After this course

A student who has done these labs can say, of any passing check, what was compared with what, on which inputs, read by which tool, and what would have had to be wrong for it to fail. They can plant faults to measure a testbench, choose and defend a tolerance, read a proof's claim for its limits and its assumptions, and trace a failure to a line.

What the course does not cover: timing after synthesis, clock-domain crossings, or anything about the physical chip. Every check here is about the Verilog text and the program it came from.
