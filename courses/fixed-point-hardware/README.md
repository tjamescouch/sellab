# Fixed-Point Hardware with SEL

A graduate-level laboratory sequence on fixed-point arithmetic and hardware compilation using [sel2rtl](https://github.com/tjamescouch/sel2rtl). Students work directly from mathematical recurrences and compiler build reports to reason about word-format sizing, build refusals, stalling, error drift, and hardware behavior.

**Audience:** advanced undergraduates or first-year graduate students in numerical methods, DSP, control, or hardware for ML. No prior Verilog or SEL is required.

## Labs

| Lab | Title | Length | Focus |
|---|---|---:|---|
| [Lab 00](lab00-rosenbrock/README.md) | One program, ten word formats | 90 min | Refusals vs. passing builds, register stalling, growing error gaps, and the stall law (`rosen.sel`) |
| [Lab 01](lab01-fir8/README.md) | The taps were right | 90 min | Solved constants and the constants the word can hold, three refusals, error in LSBs and its three sources, a passing build with a tap at zero (`fir.sel`) |
| [Lab 02](lab02-pendulum/README.md) | The registers all fit | 90 min | A refusal that names a symptom, integer bits sized from the arithmetic and not the registers, a pass as a statement about one stream (`pend.sel`) |
| [Lab 03](lab03-lms4/README.md) | The chip that learns | 90 min | Weights as registers, the error a build reports against how well it learned, step size as a word-size decision, the floor about an LSB from the target (`learn.sel`) |
| [Lab 04](lab04-xor/README.md) | Seventy-six out of seventy-six | 90 min | A right class with a wrong margin, the class as part of the check, one network on two streams, counting the inputs at risk from the float run (`xor.sel`) |
