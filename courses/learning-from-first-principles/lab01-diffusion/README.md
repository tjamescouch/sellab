# Learning from first principles, lab 01: one loss, forty problems

## An average hides what it averages, and the loss is not the pictures

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in computer science, statistics, physics or engineering.
**Prerequisites:** [lab 00](../lab00-kan/README.md). A small neural network; Gaussian noise. No prior knowledge of diffusion models.
**Tested against:** sel at commit `b264961` (its main branch) and at `49f054a` (a working checkout), with identical output on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

A diffusion model's training report is one number: a loss of 0.103. That number is an average over forty different denoising problems, from "the picture is nearly clean" to "the picture is nearly all noise". Split it up and the forty are not alike. At one end the model's error is 0.02. At the other it is 1.08, worse than answering zero every time. And the loss measures the wrong thing for the purpose: nobody wants predicted noise, they want pictures. Two trainings whose losses differ by a factor of two both make pictures that are recognised as the right class, and differ instead in how sharp they are, which the loss does not report.

Students see this with **one program**, a ten-line denoiser and its fit, trained for three lengths of time and then taken apart.

### Three trainings

| Training steps | Loss sel reports | Loss on unseen examples | Pictures recognised, of 100 | Crisp pixels |
|---:|---:|---:|---:|---:|
| 200 | 0.213 | 0.229 | 94 | 0.28 |
| 2000 | 0.103 | 0.138 | 100 | 0.60 |
| 6000 | 0.084 | 0.132 | 100 | 0.67 |

In a real sprite every pixel is crisp: the share is 1.00.

### The 2000-step model's loss, by step

| Step | Share of the input that is noise | Loss on unseen examples |
|---:|---:|---:|
| 0 | 0.0001 | 1.080 |
| 1 | 0.0066 | 0.651 |
| 5 | 0.0932 | 0.228 |
| 20 | 0.7561 | 0.060 |
| 39 | 0.9959 | 0.019 |

Answering zero would score 1.000 at every step.

### Teaching objective in one sentence

Students should leave able to break an averaged loss into its parts, to compare a loss with a trivial baseline, to tell a training loss from a loss on unseen data, and to judge a generative model by what it generates.

---

## 2. The source

Included in [`handouts/ddpm.sel`](handouts/ddpm.sel). It is the denoiser and its fit from `ddpm.sel` in sel's gallery; the gallery file goes on to draw a picture.

```math
\begin{aligned}
\mathrm{fit}&=\arg\min\ \mathbb E_{(x,y)\sim D_{\mathrm{tr}}}\ \frac1{D_{\mathrm{out}}}\sum_i\big(\mathrm{net}(x)_i-y_i\big)^2 \\
\mathrm{net}&=\mathrm{lin}(128,D_{\mathrm{out}})\circ\mathrm{res}(128)\circ\mathrm{res}(128)\circ\mathrm{lin}(D_{\mathrm{in}},128) \\
\mathrm{lin}(n,m)&:\ x\mapsto Wx+b,\qquad \mathrm{res}(d):\ x\mapsto x+W_2\,\mathrm{relu}(W_1x+b_1)+b_2
\end{aligned}
```

```sel
Xin : [N, Din]
Yeps : [N, Dout]
Dtr = data(Xin, Yeps)

lin(n, m) ? W[m, n], b[m] = \x. W x + b
res(d) ? W1[d, d], b1[d], W2[d, d], b2[d] = \x. x + W2 relu(W1 x + b1) + b2

net = lin(Din, 128) >> res(128) >> res(128) >> lin(128, Dout)

fit = @ E[(x, y) ~ Dtr] sum((net(x) - y)^2) / Dout
fit via adam(0.003, 2000) batch 128
```

```math
\text{fit}=\arg\min_{\theta}\ \mathbb{E}_{(x,\,\varepsilon)}\ \tfrac{1}{D}\,\big\lVert \mathrm{net}_\theta(x)-\varepsilon\big\rVert^2,\qquad x=\big(\sqrt{\bar\alpha_t}\,x_0+\sqrt{1-\bar\alpha_t}\;\varepsilon,\ \ \text{features of }t,\ \ \text{class}\big)
```

Things to know before class:

- **The pictures** are 8 by 8 sprites of four kinds: plus, cross, box, ring. Every pixel is -1 or +1. Each is shifted a little at random.
- **Mixing in noise.** At step `t`, a picture `x0` becomes `sqrt(k) x0 + sqrt(1 - k) e`, where `e` is Gaussian noise and `k` falls from 0.9999 at step 0 to 0.004 at step 39. So `1 - k` is the share of the result that is noise.
- **The data,** built by the driver: 8192 rows. `Xin` is a noisy picture (64 numbers), four numbers that encode the step, and four that mark the class. `Yeps` is the noise `e` that was mixed in.
- **`net`** is a small network: a linear layer, two residual blocks, a linear layer. The `?` declares its weights.
- **`fit`** minimises the squared error between the network's output and the noise, averaged over the data. Its strategy is 2000 steps of Adam on batches of 128. This kind of strategy has no notion of converged: sel reports `ran 2000 steps`.
- **Making a picture** is not in the program. Start from pure noise; forty times, ask the network for the noise, subtract a fraction of it, and add a little fresh noise. The driver does this in numpy.

---

## 3. Measured results

Produced by the driver in section 9. After training, the driver evaluates the network itself in numpy from the learned weights; that forward pass is checked against sel's.

"Unseen examples" are 4096 rows built the same way from a different random seed. "Recognised" means a made picture correlates best with the average sprite of the class it was asked for; 25 pictures per class. "Crisp pixels" is the share within 0.2 of -1 or +1.

| Training steps | Loss sel reports | Loss on unseen examples | Pictures recognised, of 100 | Crisp pixels | With no class given, recognised as plus, cross, box, ring |
|---:|---:|---:|---:|---:|---|
| 200 | 0.213 | 0.229 | 94 | 0.28 | 5, 11, 2, 6 |
| 2000 | 0.103 | 0.138 | 100 | 0.60 | 3, 7, 4, 10 |
| 6000 | 0.084 | 0.132 | 100 | 0.67 | 1, 2, 6, 15 |

| Step | Share of the input that is noise | Unseen loss, 200 steps | Unseen loss, 2000 steps | Unseen loss, 6000 steps |
|---:|---:|---:|---:|---:|
| 0 | 0.0001 | 1.090 | 1.080 | 1.086 |
| 1 | 0.0066 | 0.916 | 0.651 | 0.569 |
| 2 | 0.0194 | 0.819 | 0.459 | 0.384 |
| 5 | 0.0932 | 0.525 | 0.228 | 0.233 |
| 10 | 0.3035 | 0.242 | 0.145 | 0.146 |
| 20 | 0.7561 | 0.100 | 0.060 | 0.058 |
| 30 | 0.9592 | 0.062 | 0.023 | 0.022 |
| 39 | 0.9959 | 0.068 | 0.019 | 0.015 |

What sel prints for the 2000-step training ([`handouts/steps2000.witness.txt`](handouts/steps2000.witness.txt), which holds these two lines; the full report goes on to list twelve weight arrays):

```text
argmin fit: objective 0.10325 via adam(0.003, 2000)
  ran 2000 steps, gradient norm 1.48e-01
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab01_diffusion.py lab01_out

The driver takes about 30 seconds. It checks all three trainings against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `ddpm.sel`, the three `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**There is no live session for this lab.** The program takes its data from outside (`Xin`, `Yeps`), and the driver builds them. Students who want to run it should run the driver; it is about 200 lines of numpy around one call to sel.

[`handouts/diffusion_runs.npz`](handouts/diffusion_runs.npz) holds what the figures draw: the unseen loss at each of the forty steps for each training (`by_step_<n>`), one real sprite of each kind, one made picture of each kind from each training (`made_<n>_<kind>`), and one sprite with four amounts of noise mixed in (`noisy_<t>`). The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: what is being trained

Explain the scheme in two steps. Forward: take a sprite and mix in noise, a little at step 0, nearly all at step 39. Show [`handouts/noisy_inputs.png`](handouts/noisy_inputs.png):

<img src="handouts/noisy_inputs.png" width="520" alt="One plus-shaped sprite with four amounts of noise mixed in. At step 0, 0.01% noise, it looks clean. At step 5, 9% noise, it is speckled but plain. At step 20, 76% noise, the plus is barely visible. At step 39, 99.6% noise, nothing of it can be seen">

Backward: a network that, shown any of these along with the step number and the class, says what the noise was. Subtract it and you are a step closer to a sprite.

Students read the program. Ten lines. Find the network, the loss, and what plays the role of the data.

Train it: `ran 2000 steps`, loss 0.103.

Ask: is 0.103 good?

### 15 to 30: compared with what

Students propose a baseline. The noise has mean 0 and variance 1, so a network that always answers zero has a loss of exactly 1. The model's 0.103 is a tenth of that.

Second comparison: data it has not seen. The driver builds 4096 fresh examples. The loss on them is 0.138.

So two numbers already: 0.103 on the examples it trained on, 0.138 on ones it did not. Train three times as long and the first falls to 0.084 while the second barely moves, to 0.132. Students say what the extra 4000 steps were spent on: mostly on the particular 8192 examples.

A sentence for students:

> The loss the trainer prints is measured on the data the trainer used. It is the most flattering number available.

### 30 to 50: forty problems

The loss averages over the step number. Ask students whether denoising is equally hard at every step, and which end is harder. Take a vote.

Show [`handouts/loss_by_step.png`](handouts/loss_by_step.png):

<img src="handouts/loss_by_step.png" width="560" alt="Loss on unseen examples against step number 0 to 39 for three trainings, with a dashed line at 1.0 for always answering zero. All three start at 1.09 at step 0, above the dashed line, and fall steeply. The 2000 and 6000-step curves nearly coincide: 0.65 and 0.57 at step 1, 0.23 at step 5, 0.06 at step 20, 0.02 at step 39. The 200-step curve is higher throughout: 0.92 at step 1, 0.53 at step 5, 0.10 at step 20, 0.07 at step 39">

At step 39 the loss is 0.019. At step 0 it is 1.080: worse than always answering zero.

Students explain both ends.

- **Step 39.** The input is 99.6% noise. The noise is, nearly, the input. Copying it out is easy.
- **Step 0.** The input is 99.99% picture. The noise is there at a hundredth of the picture's size, in a sprite that was shifted by a random amount. The network cannot see it. The right answer to "what was the noise?" is "I cannot tell", which is zero, scoring 1.0. The network guesses, and scores 1.08.

So "0.138" was the average of numbers between 0.019 and 1.080. No step has a loss near 0.138 except by passing through it.

Does the failure at step 0 matter? Look at how a picture is made: at each step the network's answer is multiplied by a weight before it is subtracted. That weight is 0.01 at step 0 and 0.25 at step 39. The step where the model is worst is the step that counts least. The average loss treats them equally.

### 50 to 70: the pictures

Nobody wants the noise. Make pictures: 25 of each class from each training. Show [`handouts/made_pictures.png`](handouts/made_pictures.png):

<img src="handouts/made_pictures.png" width="760" alt="Twelve 8 by 8 pictures in three rows of four: plus, cross, box, ring. Top row, real sprites: clean two-tone shapes. Middle row, made by the 2000-step model: the same shapes, recognisable, with uneven greys and a few wrong pixels. Bottom row, made by the 200-step model: blurrier, greyer versions; the plus and cross are recognisable, the box and ring less distinct">

Two measurements, from the table of section 3:

- **Recognised as the class asked for:** 94 of 100 after 200 steps, 100 of 100 after 2000 and after 6000.
- **Crisp pixels:** 0.28, 0.60, 0.67. Real sprites: 1.00.

Students compare with the losses, 0.229, 0.138 and 0.132 on unseen data.

Between 200 and 2000 steps, everything improves. Between 2000 and 6000, the unseen loss moves by 0.006 and recognition was already perfect, and the crisp share still rises from 0.60 to 0.67. The three measures do not move together, and none of them is at the real sprites' 1.00.

Ask which measure is right. Each answers a different question: is the noise predicted, is the shape right, are the pixels right. A report that gives one of them has chosen for the reader.

### 70 to 80: does it use the label?

Make 24 pictures with no class given: the four label inputs all zero, which the model never saw in training.

From the table: recognised as plus, cross, box, ring: 3, 7, 4, 10 for the 2000-step model. It makes something, and it is spread over all four classes. Their crisp share is lower, 0.32.

So the label is doing work: with it, 100 of 100 are the class asked for. This is the kind of question lab 00 asked by reading curves. Here the model has 83,648 weights and cannot be read, so it is questioned instead: change one input, see what changes.

### 80 to 90: exit ticket

Students answer on paper:

1. The 2000-step model's loss is 1.08 at step 0. Why is that not a bug?
2. Training three times as long took the loss from 0.103 to 0.084. What did it do for unseen data, and for the pictures?
3. Name a number you have seen reported as an average, and one way you would split it.

Expected: at step 0 the noise is a ten-thousandth of the input's variance and cannot be seen, so the best answer scores 1.0 and any guess scores worse; and that step has a weight of 0.01 in making a picture. Unseen loss 0.138 to 0.132; recognition unchanged at 100; crisp pixels 0.60 to 0.67. The third is the student's own.

---

## 6. What students hand back

One page, using the tables in sections 1 and 3 and the three figures.

1. State the three trainings' losses on seen and on unseen data, and the gap for each. Say what the trend in the gap means.
2. From `loss_by_step.png`, give the range of the per-step loss for the 2000-step model and explain each end.
3. Rank the three trainings by loss, by recognition, and by crisp pixels. Say where the rankings carry different information.
4. Propose one more test of the made pictures that none of the three measures covers.

**Grading.** For question 1: gaps of 0.016, 0.035 and 0.048, growing as training lengthens: the model is fitting its own examples. For question 2: 0.019 to 1.080. For question 3: all three rank 200 last; loss and recognition barely separate 2000 from 6000, crisp pixels does. For question 4, anything that asks about variety or about copying: are the 25 pictures of a class different from one another, and are they different from the training sprites. I did not measure either. A student who quotes 0.103 as "the model's error" without saying on what has missed the lab.

---

## 7. Instructor notes

- **`ran 2000 steps`.** A stochastic strategy does not report converged or certified. The gradient norm it prints, `1.48e-01`, is on one batch.
- **The driver's forward pass** is its own numpy, asserted equal to sel's network on one input to `1e-9`, and its loss on the training rows asserted equal to sel's objective to `1e-6`.
- **Identical on both sel versions,** including the saved arrays byte for byte. The batches are drawn from a fixed seed.
- **Why step 0 scores above 1** is my reading: an estimate with any variance does worse than zero when the target cannot be seen. I did not test it further, for example by training on step 0 alone.
- **The weights 0.01 and 0.25** are `beta / sqrt(1 - kept)` at steps 0 and 39, the factor on the predicted noise in the standard reverse update.
- **The recogniser** is a correlation against the average sprite of each class. The driver asserts it gets 100 of 100 real sprites right. It is lenient: a blurred shape passes.
- **"Crisp" is my measure,** chosen because real sprites score exactly 1. The threshold 0.2 is arbitrary.
- **The pictures in the figure** are the first made of each class, not selected. The 2000-step cross has visibly wrong pixels.
- **With no class given** the inputs are outside anything the model was trained on. The counts are 24 pictures per model and should be read as "spread out", no more.
- **sel's gallery** also trains this denoiser on 32 by 32 pictures through their leading cosine-transform coefficients. That variant is not used here.

---

## 8. Checklist

- [ ] The driver runs and prints `all 3 trainings match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `ddpm.sel`, the three `*.witness.txt` files, and the figures in `handouts/`.
- [ ] Students have voted on which end of the forty steps is harder before `loss_by_step.png` is shown.

---

## 9. The driver

[`lab01_diffusion.py`](lab01_diffusion.py). It needs only sel (which comes with sellab) and numpy, and reads `handouts/ddpm.sel`. It builds the sprites and the noisy examples, trains, and makes the pictures. It writes three files holding the head of what sel printed, and `diffusion_runs.npz`, into the folder it is given, along with a `summary.md` holding the tables of section 3.
