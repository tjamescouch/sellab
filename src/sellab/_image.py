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
matrix, a different through-plane axis for a volume).  A volume is cut across
any axis, or across any direction (an oblique plane, interpolated).
"""
import re

import numpy as np

__all__ = ["Artifact", "compare", "image"]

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
        self.cut = None               # rank>=3: through-plane slice index, None = MPR
        self.plane = 0                # the axis `cut` counts along, as the MPR titles it
        self.normal = None            # an oblique plane's direction; `cut` is then
                                      # its distance in voxels from the centre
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

    def reach(self) -> int:
        """How far an oblique cut can move from the centre and still meet
        the volume, in whole voxels."""
        half = (np.array(self.rotated().shape[-3:]) - 1) / 2
        return int(np.floor(np.abs(_unit(self.normal)) @ half + 1e-9))


def _unit(normal) -> np.ndarray:
    n = np.asarray(normal, dtype=np.float64)
    if n.shape != (3,) or not np.isfinite(n).all() or not n.any():
        raise ValueError("an oblique cut needs a direction of three numbers, "
                         "not all zero")
    return n / np.linalg.norm(n)


def oblique(vol, normal, offset=0.0) -> np.ndarray:
    """The plane across `normal` (in the volume's own axes, one voxel per
    step on each), `offset` voxels from the centre, by linear interpolation.
    NaN outside the volume. For a normal along an axis this is that axis's
    slice; otherwise the picture's horizontal is the later axis, and its
    vertical the earlier one, as nearly as the plane allows."""
    vol, n = np.asarray(vol, dtype=np.float64), _unit(normal)
    # horizontal: the last axis the plane is not (nearly) square to
    k = next(k for k in (2, 1, 0) if abs(n[k]) < 0.9)
    across = np.eye(3)[k] - n[k] * n
    across /= np.linalg.norm(across)
    up = np.cross(n, across)
    up *= np.sign(up[np.argmax(np.abs(up))])
    half = (np.array(vol.shape) - 1) / 2
    ru, ra = (int(np.floor(np.abs(d) @ half + 1e-9)) for d in (up, across))
    # an even side's centre is between two voxels: land on the voxels
    su, sa = ((np.abs(d) @ half) % 1 for d in (up, across))
    gu, ga = (np.arange(-r, r + 1 + (abs(s - 0.5) < 1e-9)) - s * (abs(s - 0.5) < 1e-9)
              for r, s in ((ru, su), (ra, sa)))
    at = (half + offset * n + gu[:, None, None] * up + ga[None, :, None] * across)
    top = np.array(vol.shape) - 1
    inside = np.all((at > -1e-9) & (at < top + 1e-9), axis=-1)
    at = np.clip(at, 0, top)
    low = np.minimum(np.floor(at + 1e-9).astype(int), np.maximum(top - 1, 0))
    frac = np.clip(at - low, 0.0, 1.0)
    frac[frac < 1e-9] = 0.0
    out = np.zeros(at.shape[:2])
    for corner in np.ndindex(2, 2, 2):
        c = np.array(corner)
        w = np.prod(np.where(c, frac, 1 - frac), axis=-1)
        i, j, m = np.moveaxis(np.minimum(low + c, top), -1, 0)
        out += np.where(w > 0, w * vol[i, j, m], 0.0)   # 0 x nan is not data
    return np.where(inside, out, np.nan)


def image(art: Artifact, cmap=None, wl=None):
    """Draw one artifact by rank: returns (fig_or_None, said_text).

    cmap names the colormap for heatmaps and volumes (default viridis --
    right for a matrix; a CT slice wants gray). wl = (center, width) is
    an imaging window: greys clip outside [c - w/2, c + w/2], so two
    images in the same window are comparable -- autoscale hides exactly
    the differences a window shows."""
    import matplotlib.pyplot as plt

    cmap = cmap or "viridis"
    lohi = ((wl[0] - wl[1] / 2.0, wl[0] + wl[1] / 2.0) if wl else None)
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
            # a solved v(x, y): the FIRST variable goes horizontal, like
            # the surface plot, so the heatmap is transposed from array
            # order and both axes are labelled
            (n0, a0, b0), (n1, a1, b1) = art.axes
            extent = (a0, b0, a1, b1)
            v = v.T
            ax.set_xlabel(n0)
            ax.set_ylabel(n1)
        # index-drawn images keep square pixels (a round phantom draws
        # round); domain extents keep auto (the axes' units may differ)
        im = ax.imshow(v, origin="lower",
                       aspect="auto" if extent else "equal", cmap=cmap,
                       extent=extent,
                       vmin=lohi[0] if lohi else None,
                       vmax=lohi[1] if lohi else None)
        fig.colorbar(im, ax=ax, shrink=0.85)
        ax.set_title(f"{head}  ({v.shape[0]}x{v.shape[1]}"
                     + (", transposed" if art.rot % 2 else "")
                     + (f", window {wl[0]:g}\u00b1{wl[1] / 2:g}" if wl else "")
                     + ")", fontsize=10)
        fig.tight_layout()
        return fig, f"{head}: {v.shape[0]}x{v.shape[1]}"
    # rank 3 and up: multiplanar reformat of the LAST three axes at the
    # central leading indices -- three orthogonal central slices
    lead = tuple(s // 2 for s in v.shape[:-3])
    vol = v[lead] if lead else v
    nz, ny, nx = vol.shape
    lo, hi = lohi if lohi else (float(np.nanmin(vol)), float(np.nanmax(vol)))
    shape_s = "x".join(str(s) for s in v.shape)
    if art.cut is not None:
        # scroll mode: one slice, moved by :slice
        fig, ax = plt.subplots(figsize=(6.6, 5.2), dpi=120)
        if art.normal is not None:
            far = art.reach()
            k = art.cut = max(-far, min(int(art.cut), far))
            flat = oblique(vol, art.normal, k)
            way = ", ".join(f"{c:g}" for c in art.normal)
            where = f"oblique cut across ({way}), {k:+d} of {far} voxels from the centre"
            ax.set_xlabel("voxels")
        else:
            n = vol.shape[art.plane]
            k = art.cut = max(0, min(int(art.cut), n - 1))
            flat = np.take(vol, k, axis=art.plane)
            where = f"slice {k}/{n - 1}" + (f" along axis {art.plane}" if art.plane else "")
        im = ax.imshow(flat, origin="lower", aspect="equal", cmap=cmap,
                       vmin=lo, vmax=hi)
        fig.colorbar(im, ax=ax, shrink=0.85)
        fig.suptitle(f"{head}  {where} of {shape_s}\n"
                     "(:slice moves, :slice off for the MPR)", fontsize=10)
        fig.tight_layout()
        return fig, f"{head}: {where} of {shape_s}"
    cuts = [(vol[nz // 2, :, :], f"axis 0 = {nz // 2}"),
            (vol[:, ny // 2, :], f"axis 1 = {ny // 2}"),
            (vol[:, :, nx // 2], f"axis 2 = {nx // 2}")]
    fig, axs = plt.subplots(1, 3, figsize=(11.4, 4.0), dpi=120)
    for ax, (sl, lab) in zip(axs, cuts):
        im = ax.imshow(sl, origin="lower", aspect="equal", cmap=cmap,
                       vmin=lo, vmax=hi)
        ax.set_title(lab, fontsize=9)
    fig.colorbar(im, ax=list(axs), shrink=0.8)
    extra = f" at leading index {lead}" if lead else ""
    fig.suptitle(f"{head}  MPR of {shape_s}{extra}"
                 "  (:rotate re-slices, :slice scrolls)", fontsize=10)
    return fig, f"{head}: MPR, {shape_s}"


def compare(a, b, names=("a", "b"), cmap=None, wl=None):
    """Two curves, matrices or volumes in one window, and their difference:
    (fig, said_text).

    For two matrices, both images use the same grey levels -- the :wl window,
    or else the range of the two together -- so equal shades are equal values,
    and a - b gets its own scale symmetric about zero. For two 1-D curves,
    both are drawn on shared axes beside their difference a - b. Two volumes
    are drawn at the slice (along the first axis of the last three) that holds
    their largest difference; the numbers are over all of both."""
    import matplotlib.pyplot as plt

    a, b = (np.asarray(v, dtype=np.float64) for v in (a, b))
    for v, n in zip((a, b), names):
        if v.ndim == 0:
            raise ValueError(f"'{n}' is one number; compare takes two curves, "
                             "matrices or volumes")
    if a.ndim != b.ndim:
        deep = next((f" (a volume's slice is {n}[k])" for v, n in zip((a, b), names)
                     if v.ndim > 2), "")
        raise ValueError(f"'{names[0]}' is rank {a.ndim} but '{names[1]}' is rank {b.ndim}; "
                         f"compare takes two of the same rank{deep}")
    if a.ndim == 1:
        if a.shape != b.shape:
            raise ValueError(f"'{names[0]}' has length {a.size} but '{names[1]}' has length {b.size}")
        d = a - b
        if not np.isfinite(d).any():
            raise ValueError("the two curves share no finite point")
        worst = float(np.nanmax(np.abs(d)))
        rms = float(np.sqrt(np.nanmean(d ** 2)))
        xs = np.arange(a.size)
        fig, axs = plt.subplots(1, 2, figsize=(11.2, 4.0), dpi=120)
        axs[0].plot(xs, a, label=names[0], linewidth=1.6)
        axs[0].plot(xs, b, label=names[1], linewidth=1.6, linestyle="--")
        if wl:
            axs[0].set_ylim(wl[0] - wl[1] / 2.0, wl[0] + wl[1] / 2.0)
        axs[0].legend(frameon=False, fontsize=9)
        axs[0].set_title(f"{names[0]} vs {names[1]}", fontsize=10)
        axs[0].grid(True, alpha=0.25)
        axs[1].plot(xs, d, linewidth=1.4)
        axs[1].axhline(0.0, color="gray", linewidth=0.8, linestyle=":")
        axs[1].set_title(f"{names[0]} - {names[1]}", fontsize=10)
        axs[1].grid(True, alpha=0.25)
        for ax in axs:
            ax.title.set_parse_math(False)
        fig.tight_layout()
        return fig, (f"{names[0]} and {names[1]} ({a.size} points): "
                     f"largest difference {worst:.4g}, RMS {rms:.4g}")
    if a.shape != b.shape:
        raise ValueError(f"'{names[0]}' is {'x'.join(map(str, a.shape))} but "
                         f"'{names[1]}' is {'x'.join(map(str, b.shape))}")
    with np.errstate(invalid="ignore"):
        d = a - b
    if not np.isfinite(d).any():
        raise ValueError("the two images share no finite pixel")
    if wl:
        lo, hi = wl[0] - wl[1] / 2.0, wl[0] + wl[1] / 2.0
    else:
        lo = float(min(np.nanmin(a), np.nanmin(b)))
        hi = float(max(np.nanmax(a), np.nanmax(b)))
    worst = float(np.nanmax(np.abs(d)))
    rms = float(np.sqrt(np.nanmean(d ** 2)))
    at = ""
    if d.ndim > 2:
        k = np.unravel_index(int(np.nanargmax(np.abs(d))), d.shape)[:-2]
        a, b, d = a[k], b[k], d[k]
        at = f"[{', '.join(map(str, k))}]"
    fig, axs = plt.subplots(1, 3, figsize=(13.2, 4.2), dpi=120)
    for ax, v, n in zip(axs, (a, b), names):
        im = ax.imshow(v, origin="lower", aspect="equal", cmap=cmap or "viridis",
                       vmin=lo, vmax=hi)
        ax.set_title(n + at, fontsize=10)
        fig.colorbar(im, ax=ax, shrink=0.8)
    im = axs[2].imshow(d, origin="lower", aspect="equal", cmap="RdBu_r",
                       vmin=-(worst or 1.0), vmax=worst or 1.0)
    axs[2].set_title(f"{names[0]}{at} - {names[1]}{at}  (own scale)", fontsize=10)
    fig.colorbar(im, ax=axs[2], shrink=0.8)
    for ax in axs:
        ax.title.set_parse_math(False)
    fig.tight_layout()
    return fig, (f"{names[0]} and {names[1]}, both shown over [{lo:g}, {hi:g}]: "
                 f"largest difference {worst:.4g}, RMS {rms:.4g}"
                 + (f" over the whole of both, drawn at the slice {at} "
                    "that holds the largest" if at else ""))
