# What the defaults draw

sel's [example gallery](https://github.com/tjamescouch/sel/tree/main/examples), replayed with **no driver and no plot command**: each bare `.sel` program is solved and handed to selplot's default chooser -- the picture a sellab session gives you for free. Next to it, the figure the example's author crafted by hand. The sections and order mirror sel's own examples page exactly.

**The gap between the columns is the score.** The closer the default comes to the handcrafted picture, the better sellab's judgment is doing; an example that cannot run without its driver says so in its row, and that distance is measured too, not hidden.

12 of 48 examples draw a default picture today. Generated against the sel checkout named in `examples/manifest.json`; CI replays the quick subset and holds each row's status, target and picture kind to this file.

## Physics and PDEs

### vortex

| sellab default | handcrafted ([vortex](https://github.com/tjamescouch/sel/tree/main/examples/vortex)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'nu_high' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/vortex/vortex.png" width="420"> |

### turing

| sellab default | handcrafted ([turing](https://github.com/tjamescouch/sel/tree/main/examples/turing)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'th0' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/turing/turing.png" width="420"> |

### orbitals

| sellab default | handcrafted ([orbitals](https://github.com/tjamescouch/sel/tree/main/examples/orbitals)) |
|---|---|
| **timeout** -- no answer in 420s -- a staged or long solve | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/orbitals/orbitals.png" width="420"> |

### maxwell

| sellab default | handcrafted ([maxwell](https://github.com/tjamescouch/sel/tree/main/examples/maxwell)) |
|---|---|
| **needs-driver** -- no selection solves alone: cannot read the integration ranges in int[t: 0..Tend, x: 0..1, y: 0..1] ((gauss(t, x, y) - rho(t, x, y))^2 + (ampx(t, x, | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/maxwell/maxwell.png" width="420"> |

### choreo

| sellab default | handcrafted ([choreo](https://github.com/tjamescouch/sel/tree/main/examples/choreo)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'K' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/choreo/choreo.png" width="420"> |

### soapfilm

| sellab default | handcrafted ([soapfilm](https://github.com/tjamescouch/sel/tree/main/examples/soapfilm)) |
|---|---|
| <img src="soapfilm.png" width="420"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/soapfilm/soapfilm.png" width="420"> |

*default chose `area` -- 'u' is a where-helper built on the unknown without derivatives -- the quantity the program names*  
*argmin area: objective 1.16242 via lbfgs, converged*

### schrodinger

| sellab default | handcrafted ([schrodinger](https://github.com/tjamescouch/sel/tree/main/examples/schrodinger)) |
|---|---|
| <img src="schrodinger.png" width="420"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/schrodinger/schrodinger.png" width="420"> |

*default chose `h0` -- 'u0' is the only drawable value in the witness*  
*argmin h0: objective 0 via newton, NOT CONVERGED, violation 1.0e+00*

### bell

| sellab default | handcrafted ([bell](https://github.com/tjamescouch/sel/tree/main/examples/bell)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'bead' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/bell/bell.png" width="420"> |

### blowup

| sellab default | handcrafted ([blowup](https://github.com/tjamescouch/sel/tree/main/examples/blowup)) |
|---|---|
| **needs-driver** -- no selection solves alone: cannot read the integration range in int[y: 0.0..L] (Fpp(y) - 0.5 * y * Fp(y) - lam * F(y) + F(y)^3)^2 to give the funct | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/blowup/blowup.png" width="420"> |

### nls3d

| sellab default | handcrafted ([nls3d](https://github.com/tjamescouch/sel/tree/main/examples/nls3d)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'A0' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/nls3d/nls3d.png" width="420"> |

### stokes

| sellab default | handcrafted ([stokes](https://github.com/tjamescouch/sel/tree/main/examples/stokes)) |
|---|---|
| <img src="stokes.png" width="420"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/stokes/stokes.png" width="420"> |

*default chose `stokes` -- 'u1' is a where-helper built on the unknown without derivatives -- the quantity the program names*  
*argmin stokes: objective -0.00413757 via newton, converged, violation 8.6e-14*

### trefoil

| sellab default | handcrafted ([trefoil](https://github.com/tjamescouch/sel/tree/main/examples/trefoil)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'cx' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/trefoil/trefoil.png" width="420"> |

### pendulum

| sellab default | handcrafted ([pendulum](https://github.com/tjamescouch/sel/tree/main/examples/pendulum)) |
|---|---|
| <img src="pendulum.png" width="420"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/pendulum/pendulum.png" width="420"> |

*default chose `swing` -- 'th' is the only drawable value in the witness*  
*argmin swing: objective 6.67187e+24 via newton, NOT CONVERGED, violation 2.0e+06, equation RMS 5.8e+11 (NOT satisfied)*

## Imaging

### ct

| sellab default | handcrafted ([ct](https://github.com/tjamescouch/sel/tree/main/examples/ct)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'm' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/ct/ct.png" width="420"> |

### dicom

| sellab default | handcrafted ([dicom](https://github.com/tjamescouch/sel/tree/main/examples/dicom)) |
|---|---|
| **no-sel-file** --  | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/dicom/dicom.png" width="420"> |

### denoise

| sellab default | handcrafted ([denoise](https://github.com/tjamescouch/sel/tree/main/examples/denoise)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'y' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/denoise/denoise.png" width="420"> |

### color

| sellab default | handcrafted ([color](https://github.com/tjamescouch/sel/tree/main/examples/color)) |
|---|---|
| <img src="color.png" width="420"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/color/color.png" width="420"> |

*default chose `upsample` -- 'R' is the only drawable value in the witness*  
*argmin upsample: objective 1.91588 via newton, NOT CONVERGED, violation 6.8e-01, equation RMS 1.4e+00 (NOT satisfied)*

## Geometry and motion

### schwarz

| sellab default | handcrafted ([schwarz](https://github.com/tjamescouch/sel/tree/main/examples/schwarz)) |
|---|---|
| <img src="schwarz.png" width="420"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/schwarz/schwarz.png" width="420"> |

*default chose `schwarz` -- 'a' is the only drawable value in the witness*  
*argmin schwarz: objective 3.5216 via lbfgs(200), converged*

### dualcontour

| sellab default | handcrafted ([dualcontour](https://github.com/tjamescouch/sel/tree/main/examples/dualcontour)) |
|---|---|
| <img src="dualcontour.png" width="420"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/dualcontour/dualcontour.png" width="420"> |

*default chose `surface` -- nothing drawable in the witness*  
*argmin surface: objective 14.0737 via lbfgs(300), converged*

### transport

| sellab default | handcrafted ([transport](https://github.com/tjamescouch/sel/tree/main/examples/transport)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'n' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/transport/transport.png" width="420"> |

### geodesic

| sellab default | handcrafted ([geodesic](https://github.com/tjamescouch/sel/tree/main/examples/geodesic)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'K' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/geodesic/geodesic.png" width="420"> |

### paths

| sellab default | handcrafted ([paths](https://github.com/tjamescouch/sel/tree/main/examples/paths)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'n' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/paths/paths.png" width="420"> |

### tsp

| sellab default | handcrafted ([tsp](https://github.com/tjamescouch/sel/tree/main/examples/tsp)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'y0' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/tsp/tsp.png" width="420"> |

### curves

| sellab default | handcrafted ([curves](https://github.com/tjamescouch/sel/tree/main/examples/curves)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'depth' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/curves/curves.png" width="420"> |

### nosecone

| sellab default | handcrafted ([nosecone](https://github.com/tjamescouch/sel/tree/main/examples/nosecone)) |
|---|---|
| **needs-driver** -- no selection solves alone: '*' needs tensors on both sides | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/nosecone/nosecone.png" width="420"> |

### swarm

| sellab default | handcrafted ([swarm](https://github.com/tjamescouch/sel/tree/main/examples/swarm)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'T1' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/swarm/swarm.png" width="420"> |

## Finance and stochastics

### merton

| sellab default | handcrafted ([merton](https://github.com/tjamescouch/sel/tree/main/examples/merton)) |
|---|---|
| <img src="merton.png" width="420"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/merton/merton.png" width="420"> |

*default chose `hjb` -- 'ht' is a where-helper built on the unknown without derivatives -- the quantity the program names*  
*argmin hjb: objective 1.09285e-05 via adam(0.003, 20000), no convergence verdict (fixed budget), equation RMS 2.6e-03*

### wiener

| sellab default | handcrafted ([wiener](https://github.com/tjamescouch/sel/tree/main/examples/wiener)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'zs' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/wiener/wiener.png" width="420"> |

### frontier

| sellab default | handcrafted ([frontier](https://github.com/tjamescouch/sel/tree/main/examples/frontier)) |
|---|---|
| **needs-driver** -- no selection solves alone: int() argument must be a string, a bytes-like object or a real number, not 'NormalFamily' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/frontier/frontier.png" width="420"> |

## Learning

### kan

| sellab default | handcrafted ([kan](https://github.com/tjamescouch/sel/tree/main/examples/kan)) |
|---|---|
| <img src="kan.png" width="420"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/kan/kan.png" width="420"> |

*default chose `kan` -- nothing drawable in the witness*  
*argmin kan: objective 1.71974e-06 via lbfgs(8000), converged*

### diffusion

| sellab default | handcrafted ([diffusion](https://github.com/tjamescouch/sel/tree/main/examples/diffusion)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'Xin' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/diffusion/diffusion.png" width="420"> |

### stories

| sellab default | handcrafted ([stories](https://github.com/tjamescouch/sel/tree/main/examples/stories)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'Str' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/stories/stories.png" width="420"> |

### modern

| sellab default | handcrafted ([modern](https://github.com/tjamescouch/sel/tree/main/examples/modern)) |
|---|---|
| <img src="modern.png" width="420"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/modern/modern.png" width="420"> |

*default chose `fit` -- 'modern0.Em' is the selection's first unknown*  
*argmin fit: objective 0.464529 via adam(0.01, 500), no convergence verdict (fixed budget)*

### video

| sellab default | handcrafted ([video](https://github.com/tjamescouch/sel/tree/main/examples/video)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'n' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/video/video.png" width="420"> |

### circuit

| sellab default | handcrafted ([circuit](https://github.com/tjamescouch/sel/tree/main/examples/circuit)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'nf' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/circuit/circuit.png" width="420"> |

### tline

| sellab default | handcrafted ([tline](https://github.com/tjamescouch/sel/tree/main/examples/tline)) |
|---|---|
| **needs-driver** -- no selection solves alone: cannot read the integration range in int[r: a..b] pi * r * ('[r] f(r))^2 to give the function unknown its domain: write  | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/tline/tline.png" width="420"> |

### overdrive

| sellab default | handcrafted ([overdrive](https://github.com/tjamescouch/sel/tree/main/examples/overdrive)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'Vin' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/overdrive/overdrive.png" width="420"> |

### schmitt

| sellab default | handcrafted ([schmitt](https://github.com/tjamescouch/sel/tree/main/examples/schmitt)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'beta_s' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/schmitt/schmitt.png" width="420"> |

### pll

| sellab default | handcrafted ([pll](https://github.com/tjamescouch/sel/tree/main/examples/pll)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'k0' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/pll/pll.png" width="420"> |

### lqr

| sellab default | handcrafted ([lqr](https://github.com/tjamescouch/sel/tree/main/examples/lqr)) |
|---|---|
| **needs-driver** -- no selection solves alone: int() argument must be a string, a bytes-like object or a real number, not 'Builtin' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/lqr/lqr.png" width="420"> |

### bec

| sellab default | handcrafted ([bec](https://github.com/tjamescouch/sel/tree/main/examples/bec)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'g' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/bec/bec.png" width="420"> |

### codec

| sellab default | handcrafted ([codec](https://github.com/tjamescouch/sel/tree/main/examples/codec)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'X' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/codec/codec.png" width="420"> |

### transformer

| sellab default | handcrafted ([transformer](https://github.com/tjamescouch/sel/tree/main/examples/transformer)) |
|---|---|
| <img src="transformer.png" width="420"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/transformer/transformer.png" width="420"> |

*default chose `fit` -- 'embed0.Em' is the selection's first unknown*  
*argmin fit: objective 0.44787 via adam(0.01, 500), no convergence verdict (fixed budget)*

### grpo

| sellab default | handcrafted ([grpo](https://github.com/tjamescouch/sel/tree/main/examples/grpo)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'W0' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/grpo/grpo.png" width="420"> |

### zoo

| sellab default | handcrafted ([zoo](https://github.com/tjamescouch/sel/tree/main/examples/zoo)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'zoo_C' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/zoo/zoo.png" width="420"> |

### hello

| sellab default | handcrafted ([hello](https://github.com/tjamescouch/sel/tree/main/examples/hello)) |
|---|---|
| <img src="hello.png" width="420"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/hello/hello.png" width="420"> |

*default chose `fit` -- 'bigram0.Wt' is the only drawable value in the witness*  
*argmin fit: objective 2.46133 via adam(0.05, 3000), no convergence verdict (fixed budget)*

## Solvers and machinery

### optimizers

| sellab default | handcrafted ([optimizers](https://github.com/tjamescouch/sel/tree/main/examples/optimizers)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'p0' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/optimizers/optimizers.png" width="420"> |

### bilevel

| sellab default | handcrafted ([bilevel](https://github.com/tjamescouch/sel/tree/main/examples/bilevel)) |
|---|---|
| **needs-driver** -- no selection solves alone: unknown name 'yva' | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/bilevel/bilevel.png" width="420"> |

