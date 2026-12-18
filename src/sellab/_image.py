"""Polymorphic imaging of a session's tensor artifacts.

Every mathematical object a solve or a :data binding produces can be
LOOKED AT, whatever its rank: a scalar prints, a vector draws as a line,
a matrix as a heatmap, a rank-3 tensor as a multiplanar reformat (the
three orthogonal central slices, the way a CT viewer shows a volume),
and higher ranks as the MPR of their last three axes at the central
leading indices.  A solved function is an artifact too: it samples
itself on its own domain (ChebFn carries [a, b]; ChebNFn carries its
domains), so the graph is what you step through, not the coefficients.

The session keeps these in one ordered collection; the REPL's :step
walks it, and :rotate re-slices the current one (transpose for a
matrix, a different through-plane axis for a volume).
"""
import re

import numpy as np

__all__ = ["Artifact", "image"]

# sampling resolution per function arity (kept modest: inspection, not export)
_FN_PTS = {1: 601, 2: 161, 3: 49}


class Artifact:
    """One inspectable object: a name, where it came from, and a lazily
    sampled array value.  `rot` is the current axis rotation, advanced by
    the REPL's :rotate and applied at image time."""

    def __init__(self, name, raw, origin=""):
        self.name = name
        self.raw = raw
        self.origin = origin          # "solve h1s", "data", ...
        self.rot = 0
        self._value = None            # sampled/cached array
        self._axes = None             # per-axis (label, lo, hi) when known

    # ------------------------------------------------------------- sampling
    @property
    def value(self) -> np.ndarray:
        if self._value is None:
            self._value, self._axes = self._materialize()
        return self._value

    @property
    def axes(self):
        _ = self.value
        return self._axes

    def _materialize(self):
        raw = self.raw
        fn = getattr(raw, "fn", None)
        if fn is not None and hasattr(raw, "coefficients"):
            # a solved function variable: sample it on its own domain
            doms = None
            if hasattr(fn, "domains") and fn.domains:
                doms = [(float(a), float(b)) for a, b in fn.domains]
            elif hasattr(fn, "a") and hasattr(fn, "b"):
                doms = [(float(fn.a), float(fn.b))]
            if doms and len(doms) in _FN_PTS:
                n = _FN_PTS[len(doms)]
                grids = [np.linspace(a, b, n) for a, b in doms]
                mesh = np.meshgrid(*grids, indexing="ij")
                try:
                    val = np.asarray(raw(*mesh), dtype=np.float64)
                    axes = [(f"x{k}", a, b) for k, (a, b) in enumerate(doms)]
                    return val, axes
                except Exception:
                    pass
            # arity past 3, or a sampling failure: the coefficients are
            # still a tensor worth looking at, and the label says so
            self.name = f"{self.name} (cheb coefficients)"
            return np.asarray(raw.coefficients, dtype=np.float64), None
        return np.asarray(raw, dtype=np.float64), None

    # ------------------------------------------------------------- describe
    def describe(self) -> str:
        fn = getattr(self.raw, "fn", None)
        if fn is not None and self._value is None:
            return re.sub(r"^<function variable |>$", "", repr(fn))
        v = self.value
        if v.ndim == 0:
            return f"scalar {float(v):.6g}"
        return f"{'x'.join(str(s) for s in v.shape)} array"

    def rotated(self) -> np.ndarray:
        """The value under the current rotation: axes rolled so a
        different one is through-plane.  rot cycles."""
        v = self.value
        if v.ndim < 2:
            return v
        return np.transpose(v, np.roll(np.arange(v.ndim), -(self.rot % v.ndim)))


def image(art: Artifact):
    """Draw one artifact by rank: returns (fig_or_None, said_text)."""
    import matplotlib.pyplot as plt

    v = art.rotated()
    head = f"{art.name}  [{art.origin}]" if art.origin else art.name
    if v.ndim == 0:
        return None, f"{head} = {float(v):.10g}"
    if v.ndim == 1:
        fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=120)
        if art.axes and len(art.axes) == 1:
            _, a, b = art.axes[0]
            ax.plot(np.linspace(a, b, v.size), v, lw=1.6)
            ax.set_xlabel(f"on [{a:g}, {b:g}]")
        else:
            ax.plot(v, lw=1.6)
            ax.set_xlabel("index")
        ax.set_title(head, fontsize=10)
        ax.grid(True, alpha=0.25)
        fig.tight_layout()
        return fig, f"{head}: {v.size} points"
    if v.ndim == 2:
        fig, ax = plt.subplots(figsize=(6.6, 5.2), dpi=120)
        extent = None
        if art.axes and len(art.axes) == 2 and art.rot % 2 == 0:
            (_, a0, b0), (_, a1, b1) = art.axes
            extent = (a1, b1, a0, b0)
        im = ax.imshow(v, origin="lower", aspect="auto", cmap="viridis",
                       extent=extent)
        fig.colorbar(im, ax=ax, shrink=0.85)
        ax.set_title(f"{head}  ({v.shape[0]}x{v.shape[1]}"
                     + (", transposed" if art.rot % 2 else "") + ")",
                     fontsize=10)
        fig.tight_layout()
        return fig, f"{head}: {v.shape[0]}x{v.shape[1]}"
    # rank 3 and up: multiplanar reformat of the LAST three axes at the
    # central leading indices -- three orthogonal central slices
    lead = tuple(s // 2 for s in v.shape[:-3])
    vol = v[lead] if lead else v
    nz, ny, nx = vol.shape
    cuts = [(vol[nz // 2, :, :], f"axis 0 = {nz // 2}"),
            (vol[:, ny // 2, :], f"axis 1 = {ny // 2}"),
            (vol[:, :, nx // 2], f"axis 2 = {nx // 2}")]
    fig, axs = plt.subplots(1, 3, figsize=(11.4, 4.0), dpi=120)
    lo, hi = float(np.nanmin(vol)), float(np.nanmax(vol))
    for ax, (sl, lab) in zip(axs, cuts):
        im = ax.imshow(sl, origin="lower", aspect="auto", cmap="viridis",
                       vmin=lo, vmax=hi)
        ax.set_title(lab, fontsize=9)
    fig.colorbar(im, ax=list(axs), shrink=0.8)
    extra = f" at leading index {lead}" if lead else ""
    fig.suptitle(f"{head}  MPR of {'x'.join(str(s) for s in v.shape)}{extra}"
                 "  (:rotate re-slices)", fontsize=10)
    return fig, f"{head}: MPR, {'x'.join(str(s) for s in v.shape)}"
