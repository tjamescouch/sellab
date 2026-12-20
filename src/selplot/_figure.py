"""A figure in several panels, each a stack of layers.

Every layer is plain data, so what a figure shows is testable without
pixels; draw_figure is the only part that knows matplotlib."""
from __future__ import annotations

import textwrap
from dataclasses import dataclass, field

import numpy as np

LIGHT = ["#2a6f97", "#d1603d", "#2a9d8f", "#c79a1e", "#7b5ea7", "#6b6b6b", "#b5476b"]
DARK = ["#4fb3f0", "#ff8a5c", "#45d6a6", "#ffcf4d", "#b79cff", "#b8bec9", "#ff7eb0"]
SIGNED = {"RdBu", "RdBu_r", "coolwarm", "berlin", "bwr", "seismic", "PiYG", "PuOr"}
SOLID = {"points3", "path3", "surface", "floor"}       # layers that need a 3D panel


@dataclass
class Layer:
    kind: str                       # curve | path | points | bars | image | lines | stream | arrows | ...
    x: object = None
    y: object = None
    z: object = None
    label: str = ""
    opts: dict = field(default_factory=dict)


@dataclass
class Panel:
    title: str = ""
    xlabel: str = ""
    ylabel: str = ""
    opts: dict = field(default_factory=dict)
    layers: list = field(default_factory=list)


def crossings(f, axes):
    """Where a function sampled on a grid changes sign: one point on each grid
    edge that crosses zero, placed by linear interpolation."""
    out = []
    for d in range(3):
        a = np.moveaxis(f, d, 0)
        lo, hi = a[:-1], a[1:]
        k = np.argwhere(lo * hi < 0)
        t = lo[tuple(k.T)] / (lo[tuple(k.T)] - hi[tuple(k.T)])
        order = [d] + [e for e in range(3) if e != d]
        p = np.empty((len(k), 3))
        for c, e in enumerate(order):
            p[:, e] = axes[e][k[:, c]]
        p[:, d] += t * (axes[d][k[:, 0] + 1] - axes[d][k[:, 0]])
        out.append(p)
    return np.concatenate(out)


def _dark():
    import matplotlib.pyplot as plt
    from matplotlib.colors import to_rgb
    return sum(to_rgb(plt.rcParams["figure.facecolor"])) < 1.5


def _range(z, opts):
    z = z[np.isfinite(z)]
    lo, hi = (float(z.min()), float(z.max())) if z.size else (0.0, 1.0)
    if "range" in opts:
        return opts["range"]
    if "cmap" in opts and opts["cmap"] not in SIGNED:
        return lo, hi
    if lo < -0.2 * hi and hi > -0.2 * lo:     # a signed field: zero in the middle
        return -max(-lo, hi), max(-lo, hi)
    return lo, hi


def _cmap(layer, signed, dark):
    return layer.opts.get("cmap") or (("berlin" if dark else "RdBu_r") if signed
                                      else "magma" if dark else "viridis")


def _layer(fig, ax, la, color, dark):
    import matplotlib.pyplot as plt
    ink = plt.rcParams["text.color"]
    o, k = la.opts, la.kind
    color = o.get("color", color)
    label = la.label or None
    style = {"lw": o.get("width", 1.8), "ls": "--" if o.get("dashed") else "-"}
    if k in ("curve", "path"):
        ax.plot(la.x, la.y, color=color, label=label, **style)
    elif k == "fill":
        ax.fill_between(la.x, la.y, o.get("base", 0.0), color=color, alpha=0.25, lw=0, label=label)
    elif k == "points":
        if la.z is not None:
            lo, hi = _range(la.z, o)
            im = ax.scatter(la.x, la.y, c=la.z, s=o.get("size", 14), vmin=lo, vmax=hi, zorder=3,
                            cmap=_cmap(la, lo < 0 < hi, dark), linewidths=0)
            if o.get("bar"):
                fig.colorbar(im, ax=ax, shrink=0.85)
        else:
            ax.scatter(la.x, la.y, color=color, s=o.get("size", 14), label=label, zorder=3,
                       linewidths=0)
    elif k == "bars":
        ax.bar(la.x, la.y, color=[(DARK if dark else LIGHT)[i % 7] for i in range(len(la.y))]
               if o.get("each") else color, label=label, width=o.get("width", 0.7))
        if o.get("names"):
            ax.set_xticks(la.x, o["names"])
    elif k == "image":
        lo, hi = _range(la.z, o)
        im = ax.imshow(la.z, origin=o.get("origin", "lower"), extent=o.get("extent"),
                       cmap=_cmap(la, lo < 0 < hi, dark), vmin=lo, vmax=hi,
                       aspect=o.get("aspect", "equal"), interpolation=o.get("smooth", "nearest"))
        if o.get("bar"):
            fig.colorbar(im, ax=ax, shrink=0.8)
    elif k == "lines":
        ax.contour(la.x, la.y, la.z, levels=o.get("levels", 12), colors=o.get("color", ink),
                   linewidths=0.7, alpha=0.45, linestyles="-")
    elif k == "stream":
        u, v = la.z
        speed = np.hypot(u, v)
        kw = ({"color": o.get("color", ink), "linewidth": 0.8} if o.get("plain")
              else {"color": speed, "cmap": o.get("cmap", "viridis"), "linewidth": 1.1})
        ax.streamplot(la.x, la.y, u, v, density=o.get("density", 1.3), arrowsize=0.8, **kw)
        ax.set_xlim(la.x[0], la.x[-1])
        ax.set_ylim(la.y[0], la.y[-1])
    elif k == "arrows":
        u, v = la.z
        big = float(np.nanmax(np.hypot(u, v))) or 1.0
        ax.quiver(la.x, la.y, u, v, color=o.get("color", ink), alpha=0.8, width=0.0035,
                  pivot="mid", angles="xy", scale_units="width", scale=big * len(la.x) / 1.4)
    elif k == "points3":
        p = la.x
        ax.scatter(*p.T, c=p[:, 2] if la.z is None else la.z, cmap=o.get("cmap", "viridis"),
                   s=o.get("size", 5), linewidths=0)
    elif k == "path3":
        ax.plot(*la.x.T, color=color, label=label, zorder=5,
                **{**style, "lw": o.get("width", 2.4)})
    elif k == "surface":
        ax.plot_surface(la.x, la.y, la.z, cmap=_cmap(la, False, dark), linewidth=0,
                        antialiased=True, rstride=1, cstride=1)
    elif k == "floor":
        ax.contourf(la.x, la.y, la.z, levels=24, zdir="z", offset=o.get("base", 0.0),
                    cmap=_cmap(la, False, dark), zorder=0)
    else:
        raise ValueError(f"unknown layer '{k}'")


def draw_figure(panels, title="", warn="", fig=None):
    import matplotlib.pyplot as plt
    dark = _dark()
    n = len(panels)
    cols = min(n, 5) if n <= 3 or n == 5 else 2 if n == 4 else 3 if n <= 9 else 4
    rows = -(-n // cols)
    if fig is None:
        fig = plt.figure(figsize=(max(6.4, 4.5 * cols), 4.5 if rows == 1 else 3.7 * rows),
                         layout="constrained")
    for i, p in enumerate(panels):
        solid = any(la.kind in SOLID for la in p.layers)
        # what is added last is drawn on top, in 3D too
        ax = fig.add_subplot(rows, cols, i + 1, **({"projection": "3d", "computed_zorder": False}
                                                   if solid else {}))
        flat = any(la.kind in ("image", "stream") for la in p.layers)
        shade = 0
        for la in p.layers:
            again = bool(la.opts.get("again"))          # the points on the curve before them
            _layer(fig, ax, la, (DARK if dark else LIGHT)[(shade - again) % 7], dark)
            shade += (la.kind in ("curve", "path", "path3", "points", "bars")
                      and "color" not in la.opts and not again)
        o = p.opts
        if not solid and not flat and not o.get("bare"):
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
            ax.grid(True, alpha=0.2, lw=0.6)
        if o.get("bare"):
            ax.set_axis_off()
        if "view" in o:
            ax.view_init(*o["view"])
        if solid:
            if o.get("equal"):
                ax.set_aspect("equal")
            ax.set_box_aspect(None, zoom=o.get("zoom", 1.0))
        elif o.get("equal"):
            ax.set_aspect("equal", adjustable="box")
        for w in ("x", "y"):
            if o.get(f"log{w}"):
                getattr(ax, f"set_{w}scale")("log")
            if f"{w}lim" in o:
                getattr(ax, f"set_{w}lim")(*o[f"{w}lim"])
        if o.get("down"):
            ax.invert_yaxis()
        ax.set_xlabel(p.xlabel)
        ax.set_ylabel(p.ylabel)
        ax.set_title(p.title, fontsize=11).set_parse_math(False)
        if any(la.label for la in p.layers):
            for t in ax.legend(fontsize=8, frameon=flat, framealpha=0.6).get_texts():
                t.set_parse_math(False)
    if title:
        wide = int(fig.get_figwidth() * 12)
        lines = [w for ln in title.splitlines() for w in textwrap.wrap(ln, wide)]
        fig.suptitle("\n".join(lines), fontsize=10).set_parse_math(False)
    if warn:
        fig.supxlabel(warn, fontsize=9, color="crimson", fontweight="bold")
    return fig
