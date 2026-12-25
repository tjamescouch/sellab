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
