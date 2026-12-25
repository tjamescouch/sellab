# Circuits and Control

A laboratory course built on [sel](https://github.com/tjamescouch/sel) and [sellab](https://github.com/tjamescouch/sellab). A circuit's operating point minimises a function of its voltages; a controller's gains or its whole control sequence minimise a cost. Written as selections, both can be drawn as landscapes, and what goes wrong with them shows there.

**The one claim it teaches:** a circuit or controller is a selection, and its failure modes show in the landscape.

**Audience:** advanced undergraduates or first-year graduate students in electrical engineering, control or applied mathematics.

**Prerequisite:** [Selections and Solvers](../selections-and-solvers/README.md).

## Labs

| Lab | Title | Length | Focus |
|---|---|---:|---|
| [Lab 00](lab00-tunnel/README.md) | Two operating points, and which one you get | 90 min | A tunnel diode: two certified answers, the start that separates them, and a circuit that picks by history where the solver picks by start (`tunnel.sel`) |
| [Lab 01](lab01-schmitt/README.md) | A gate that bounces, a trigger that remembers, and a solve that got the history wrong | 90 min | Waveforms as selections: a stationary point of the residual that is not a solution, flagged by its report and its value, and cured by a start with the right history (`schmitt.sel`) |
| [Lab 02](lab02-lqr/README.md) | An optimal plan, and the actuator you did not mention | 90 min | A certified plan clipped by a force limit it was never told about, the same selection with the limit written in, and a feedback law (`lqr.sel`) |
| [Lab 03](lab03-pll/README.md) | Tuning a loop, and a certified answer on the edge of a cliff | 90 min | A phase-locked loop's gains from six starts: a smooth bowl where the loop is locked, a ragged cliff where it is not, and the landscape view that tells them apart (`pll.sel`) |
| [Lab 04](lab04-pendulum/README.md) | A small residual next to a saddle | 90 min | A pendulum released near straight up: certified motions with tiny residuals and errors of a radian, the growth rate that connects them, and a zero residual on too few points (`pendulum.sel`) |
| [Lab 05](lab05-match/README.md) | Two perfect matches, and what the objective did not ask | 90 min | Stub matching from 25 starts: tied valleys, answers with negative lengths, a saddle, and two exact matches that differ twofold off the design frequency (`match.sel`) |

## How the labs fit together

| Lab | The landscape | What went wrong, and where it showed |
|---|---|---|
| 00 | two valleys of different depth | the circuit sits in the shallower one; a valley fills in and the state jumps |
| 01 | one valley per switching history | a stationary point with a residual of 0.43; the report and the value |
| 02 | one valley, then one valley with a wall | a plan that assumed an actuator with no limit; nowhere in the landscape, until the limit is written in |
| 03 | a bowl beside a ragged cliff | a certified answer on the cliff's edge, and a start that never moved; the landscape view |
| 04 | the pendulum's own, with a saddle | small residuals and errors of a radian; the note, and the growth rate at the saddle |
| 05 | many valleys, all reaching zero | negative lengths, and a twofold difference the objective never measured |

Labs 00, 01 and 03 are failures of the search. Labs 02 and 05 are failures of the statement: the program left something out. Lab 04 is a failure of neither, and of reading a residual as an error.

## After this course

Students should ask of any designed circuit or controller: how many valleys, which one am I in and how did I get there, what did the program leave out, and what does the system do with a small mistake. Courses 3 and 4 feed [Fixed-Point Hardware](../fixed-point-hardware/README.md), where a pendulum, filters and a small classifier are built in fixed-point arithmetic.
