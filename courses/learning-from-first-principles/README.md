# Learning from First Principles

A laboratory course built on [sel](https://github.com/tjamescouch/sel) and [sellab](https://github.com/tjamescouch/sellab). A machine-learning model is a function with adjustable numbers, and training it is a minimisation. In sel the whole of that fits on a screen: the model, the data, the loss. Nothing is hidden in a framework, so after training the model can be opened and looked at.

**The one claim it teaches:** a model is an objective you can write in a few lines and then inspect.

**Audience:** advanced undergraduates or first-year graduate students in computer science, statistics, physics or engineering.

**Prerequisite:** [Selections and Solvers](../selections-and-solvers/README.md).

## Labs

| Lab | Title | Length | Focus |
|---|---|---:|---|
| [Lab 00](lab00-kan/README.md) | A model you can read | 90 min | A three-edge network that recovers the parts of a formula: what reading it shows, what four different starts agree and disagree on, a start that learns nothing, and where the model stops being right (`kan.sel`) |
| [Lab 01](lab01-diffusion/README.md) | One loss, forty problems | 90 min | A ten-line diffusion denoiser: its loss against a trivial baseline, on unseen data, and split by step (0.02 to 1.08); and the pictures it makes, judged three ways that do not move together (`ddpm.sel`) |
| [Lab 02](lab02-transformer/README.md) | A loss with a floor | 90 min | A thirty-line transformer on a text with a known rule: a score placed between chance and the best possible, a gap explained by one position in twelve, a score below the floor when the mask is removed, and attention maps that show why (`transformer.sel`) |
| [Lab 03](lab03-grpo/README.md) | One reward, thirty-two learners | 90 min | A twenty-line policy-gradient method: an average reward of 0.70 that is 29 prompts near 0.79 and 3 at their start, one prompt followed round by round, and a penalty whose size sets the ceiling while its mere presence decides who is left behind (`grpo.sel`) |
