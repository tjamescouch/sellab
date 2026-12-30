# sellab

**[Open Live Browser Lab (`tjamescouch.github.io/sellab`) →](https://tjamescouch.github.io/sellab/examples/viewer/)** · Interactive REPL & witness-plotting studio (`sellab` + `selplot`) for [Selection Calculus (`sel`)](https://github.com/tjamescouch/sel) — type a selection, type its name, see the evidence-stamped figure.

| | |
| :---: | :---: |
| <img src="docs/dark/landscape.png" alt="Three wells; the answer sits in the deepest, and nothing in the window is lower"> `:landscape well ; -3..3, -3..3` | <img src="docs/dark/contour.png" alt="Isolines of the same potential with gradient arrows"> `:contour V(x, y) ; x=-3..3, y=-3..3 arrows` |
| <img src="docs/dark/spectrum.png" alt="Sixteen eigenvalues of a coupled ring, two of them negative"> `:spectrum K` | <img src="docs/dark/resid.png" alt="Residuals of a one-mode fit to a two-mode chirp, in order and as a histogram"> `:resid chirp` |

*Pure `:dark` diagnostic figures generated directly from the REPL with zero matplotlib code ([`examples/dark.py`](examples/dark.py) · [Rotating BEC vortex lattice (`docs/bec.png`)](docs/bec.png)).*

---

## Quickstart

```sh
pip install sellab                  # installs sellab + selplot + sel
pip install 'sellab[data]'          # optional: pandas + Pillow for csv() and images()
pip install 'sellab[rtl]'           # optional: sel2rtl for :fixed hardware sweeps
sellab                              # launch interactive REPL
```

Paste four lines straight into `sel>` to relax a Plateau minimal-surface soap film across a wavy wire frame:

```math
\begin{aligned}
\mathrm{area}&=\arg\min_{v}\ \int_0^1\!\!\int_0^1\sqrt{1+u_x(x,y)^2+u_y(x,y)^2}\;dx\,dy \\
u(x,y)&=a\sin(2\pi x)\,(1-y)+x(1-x)\,y(1-y)\,v(x,y),\qquad a=0.4
\end{aligned}
```

```
sel> a = 0.4
sel> area = @[v: (R, R) -> R] int[x: 0..1, y: 0..1] sqrt(1 + dx(u)(x, y)^2 + dy(u)(x, y)^2)
  ...   where u(x, y) = a sin(2 pi x) (1 - y) + x (1 - x) y (1 - y) v(x, y)
sel> area via lbfgs(100) >> newton disc v: cheb(14, 12)
sel> area                      -- converged, 1.16242; 3D surface opens
```

Or load a `.sel` model, redefine parameters live, and save the evidence-stamped figure:

```
sel> :load path/to/sel/examples/files/soapfilm/soapfilm.sel
sel> area                      -- solves, figure appears
sel> a = 0.6                   -- redefine the wire amplitude
sel> area                      -- re-solves, the new film appears
sel> :save film.png
```

---

## Core Capabilities & Commands

| Workflow | Commands / API | What It Does |
| :--- | :--- | :--- |
| **Auto-Plot Witness (`selplot`)** | `selplot.plot(w)`, `selplot.describe(w)` | Inspects domains & subjects, builds declarative plot specs, stamps objective & convergence verdict |
| **Continuation & Resolution** | `:follow fit a=-6..4 (21)`, `:refine` | Warm-continued parameter sweeps (with `ref` gap checks) and 1.5x Chebyshev basis refinement tests |
| **Five Diagnostic Views** | `:landscape`, `:contour`, `:spectrum`, `:resid`, `:cloud` | Objective valleys, gradient isolines, eigen/Hessian curvature, residual histograms, and 3D orbital clouds |
| **Multi-Panel Figure DSL** | `:panel`, `:add <layer>`, `:figure` | Layer `curve`, `fill`, `path`, `points`, `bars`, `image`, `lines`, `stream`, `surface`, `zero`, `levels`, `follow` |
| **Tensor Artifacts & Imaging** | `:artifacts`, `:step`, `:slice`, `:wl`, `:compare` | Walk every tensor (lines, heatmaps, 3-axis CT slices) with shared window/level and side-by-side diffs |
| **Data & Fixed-Point RTL** | `:use <loader>`, `:data`, `:fixed fn(d) Q8.16` | Bind arrays/weights or compile & sweep [`sel2rtl`](https://github.com/tjamescouch/sel2rtl) fixed-point hardware formats live |

All four data-fitting spellings work interchangeably over arrays bound via `:data` or `Session(data=...)`:

```math
\begin{aligned}
\mathrm{fit}&=\arg\min_{w,\,b\,\in\,\mathbb R}\ \mathbb E_{(x,y)\sim D}\ (w\,x+b-y)^2,\qquad D=\mathrm{data}(X,Y) \\
\mathrm{fit}&=\arg\min_{w,\,b\,\in\,\mathbb R}\ \sum_i\ (w\,X_i+b-Y_i)^2 \\
\mathrm{fit}&=\arg\min_{w,\,b\,\in\,\mathbb R}\ \mathrm{mean}_i\ (w\,X_i+b-Y_i)^2
\end{aligned}
```

```sel
D = data(X, Y)
fit = @[w: R, b: R] E[(x, y) ~ D] (w * x + b - y)^2
fit = @[w: R, b: R] E[(x, y) ~ data(X, Y)] (w * x + b - y)^2
fit = @[w: R, b: R] +[i] (w * X[i] + b - Y[i])^2
fit = @[w: R, b: R] mean((w * X + b - Y)^2)
```

---

## Documentation, Gallery & Courses

- **[Live Browser Lab](https://tjamescouch.github.io/sellab/examples/viewer/)** — `sel` REPL running client-side in WebAssembly/WebGPU via `sel2metal`.
- **[`owl/product.md`](owl/product.md)** — declarative OWL system specification.
- **[`docs/REFERENCE.md`](docs/REFERENCE.md)** — full command reference, `selplot` 3-stage pipeline, BEC vortex hero, caveats, and test guide.
- **[`examples/`](examples/README.md)** — side-by-side replay of `sel`'s gallery next to hand-crafted reference figures.
- **[`courses/`](courses/README.md)** — graduate lab courses, starting with [Fixed-Point Hardware with SEL](courses/fixed-point-hardware/README.md).

---

## License

[MIT](LICENSE)
