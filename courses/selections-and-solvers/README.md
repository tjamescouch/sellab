# Selections and Solvers

The foundation course for the laboratory sequences built on [sel](https://github.com/tjamescouch/sel) and [sellab](https://github.com/tjamescouch/sellab). A selection states what is wanted as the minimiser of something; a solver goes looking for it. This course is about the gap between the two: what a solver's report claims, what it leaves unsaid, and how a picture of the problem closes part of the distance.

**The one claim it teaches:** "converged" is a local claim, and the picture tells you whether it was the right valley.

**Audience:** advanced undergraduates or first-year graduate students who will use an optimiser in their own work. No prior SEL is required.

**It is the prerequisite for the other courses.** The branches (physics by minimisation, inverse problems and imaging, circuits and control, learning from first principles) and the hardware course each assume students can read an answer's claim about itself and know to check it.

## Labs

| Lab | Title | Length | Focus |
|---|---|---:|---|
| [Lab 00](lab00-wells/README.md) | Thirteen answers to one question | 90 min | What `converged` says and does not, starts and methods, saddles, a grid of 441 starts, checking an answer against the landscape (`wells.sel`) |
| [Lab 01](lab01-optimizers/README.md) | Five hundred steps | 90 min | What `ran N steps` says and does not, three hand-written update rules, budgets, a rule that loops, reading the gradient (`optimizers.sel`) |
| [Lab 02](lab02-chirp/README.md) | What the fit left over | 90 min | A fit that is converged, the same from every start, and wrong about what it measured; leftovers against time and by frequency; a model's failure against a solver's (`chirp.sel`) |
| [Lab 03](lab03-bilevel/README.md) | A selection inside a selection | 90 min | Two levels and two reports, a penalty chosen on validation points, a flat stretch that passes for a minimum, the wrong points, how far the answer moves with the points (`hypertune.sel`) |

## Topics slated for later labs

Not yet written. Each names the example in sel's gallery it would start from:

- **A model as a selection (`hello`):** the same reading of an answer, when the unknowns are too many to draw
