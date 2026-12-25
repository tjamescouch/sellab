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
| [Lab 04](lab04-slowrl/README.md) | A fall needs a control | 90 min | A predictor with a router trained by reward: the loss falls 1.39 to 0.83, and to 0.84 with the router frozen; what the router did learn, how much a perfect router would have gained, and the two positions that account for it (`slowrl.sel`) |

## How the labs fit together

| Lab | The number reported | What it did not say | How it was opened |
|---|---|---|---|
| 00 | a loss of 1.6e-06 from four starts | four different sets of curves behind one function; a start that converged having learned nothing; an error of 520 outside the data | read the curves; change the start; evaluate where there were no data |
| 01 | a loss of 0.103 | forty per-step losses from 0.02 to 1.08; 0.138 on unseen data; pictures whose sharpness the loss does not track | a trivial baseline; unseen data; split by step; look at what is made |
| 02 | a loss of 0.437, then 0.031 | one position in twelve with nothing to go on; a model that sees the answer | a floor and a chance level known in advance; split by position; attention maps |
| 03 | a reward of 0.70 | 29 prompts near 0.79 and 3 where they started; one term with two different effects | split by prompt; follow one prompt; change the term's size, then remove it |
| 04 | a loss that fell from 1.39 to 0.83 | the same fall without the learner credited for it | a control arm; a best-case arm; split by position |

In every lab the reported number was correct. In labs 01 to 04 it was an average, and the members of the average were nothing like it; in labs 02 to 04 they fell into two groups, solved and not. Labs 02 and 04 had a floor known from outside, which is what made a number below it, or a gap above it, mean something. Labs 03 and 04 changed the experiment to test an explanation: a term made smaller and then removed, a learner switched off.

## After this course

Students should ask of any reported loss or reward: what is it an average over, and what do the members look like; what would a trivial method score, and what is the best any method could; was it measured on data the training saw; what would have happened without the part being credited; and has anyone looked at what the model actually produces.
