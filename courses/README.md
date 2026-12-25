# Courses

Graduate-level laboratory courses built around [sel](https://github.com/tjamescouch/sel) and its companion tools. Each course is a directory of numbered lab folders containing an instructor guide, reproducible drivers with pinned outputs, and ready-to-distribute handouts.

| Course | Focus | Labs |
|---|---|---:|
| [Selections and Solvers](selections-and-solvers/README.md) | The foundation: what a solver's report claims, starts and methods, and budgets and update rules, what a fit leaves over, nested selections, a model too large to draw, and checking an answer against a picture | 5 |
| [Physics by Minimisation](physics-by-minimisation/README.md) | Functions as unknowns: what a basis can and cannot express, and how to check it | 6 |
| [Inverse Problems and Imaging](inverse-problems-and-imaging/README.md) | Reconstruction as a selection: what a fit leaves over, what the data do not determine, what a denoiser removes, and where the error lives | 5 |
| [Circuits and Control](circuits-and-control/README.md) | Circuits and controllers as selections: operating points, memory, limits, ties, and failures read off the landscape | 6 |
| [Learning from First Principles](learning-from-first-principles/README.md) | Models written out in a few lines, trained, and then opened and read | 5 |
| [Fixed-Point Hardware with SEL](fixed-point-hardware/README.md) | Fixed-point word formats, refusals, stalling, solved constants, learning on the chip, a classifier's margins, and RTL compilation with `sel2rtl` | 5 |
| [Verifying Hardware](verifying-hardware/README.md) | What a pass is made of: planted faults, a second simulator, a program as the reference, and proofs | 2 |

## Layout

```text
courses/
  replay.py                # replays every lab's figures.txt (--write / --check)
  <course-slug>/
    README.md              # course overview and lab table
    lab00-<topic>/
      README.md            # instructor guide, schedule, exercises, grading
      figures.txt          # sellab REPL recipes for the lab's figures (checked in CI)
      <driver>.py          # reproducible script with pinned results
      handouts/            # source, what the tools printed, data for the figures, and PNGs
```
