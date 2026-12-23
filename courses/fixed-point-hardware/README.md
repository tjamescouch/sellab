# Fixed-Point Hardware with SEL

A graduate-level laboratory sequence on fixed-point arithmetic and hardware compilation using [sel2rtl](https://github.com/tjamescouch/sel2rtl). Students work directly from mathematical recurrences and compiler build reports to reason about word-format sizing, build refusals, stalling, error drift, and hardware behavior.

**Audience:** advanced undergraduates or first-year graduate students in numerical methods, DSP, control, or hardware for ML. No prior Verilog or SEL is required.

## Labs

| Lab | Title | Length | Focus |
|---|---|---:|---|
| [Lab 00](lab00-rosenbrock/README.md) | One program, ten word formats | 90 min | Refusals vs. passing builds, register stalling, growing error gaps, and the stall law (`rosen.sel`) |

## Topics slated for later labs

Not yet written; noted in Lab 00's instructor notes as natural follow-ons:

- **FIR filter (`fir8`):** solved constants, stream-tail refusal, tap recovery vs. datapath error
- **Inverted pendulum (`pend16`):** runtime register overflow refusal
- **Adaptive learner (`lms4`):** weights-as-registers in fixed point
- **Decision margin (XOR):** a right classification hiding a wrong margin
