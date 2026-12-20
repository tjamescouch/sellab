"""Matplotlib for the views of _views.py."""
from __future__ import annotations

import textwrap

import numpy as np

BLUE, ORANGE, GREY = "#257de0", "#f47230", "#8a8a8a"
VIEWS = {"landscape", "contour", "spectrum", "resid", "cloud"}


def _ink():
    import matplotlib.pyplot as plt
    return plt.rcParams["text.color"], plt.rcParams["axes.facecolor"]


def _quiet(ax, grid="both"):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    if grid:
        ax.grid(True, axis=grid, alpha=0.25, lw=0.6)
        ax.set_axisbelow(True)


def _rings(z, at_bottom: bool):
    """Contour levels that crowd toward the answer: evenly spaced rings on a
    quadratic bowl. The top decile is left to the last band."""
    v = z[np.isfinite(z)]
    lo, hi = float(v.min()), float(np.percentile(v, 90))
    if not hi > lo:
        hi = float(v.max())
    if not hi > lo:
        return None
    t = np.linspace(0, 1, 11)
    return lo + (hi - lo) * (t ** 2 if at_bottom else 1 - (1 - t) ** 2)


def _isolines(fig, ax, x, y, z, levels, cmap, label):
    import matplotlib.pyplot as plt
    ink, _ = _ink()
    if not np.isfinite(z).any() or np.nanmax(z) == np.nanmin(z):
        ax.text(0.5, 0.5, "constant here", transform=ax.transAxes, ha="center")
        return
    kw = {"cmap": cmap or "Blues"}
    lo, hi = float(np.nanmin(z)), float(np.nanmax(z))
    if levels is None:
        from matplotlib.ticker import MaxNLocator
        levels = MaxNLocator(12).tick_values(lo, hi)
        if cmap is None and lo < -0.05 * hi and hi > -0.05 * lo:
            # the sign is part of the story: two hues about a neutral zero
            big = max(-lo, hi)
            kw = {"cmap": "RdBu_r", "vmin": -big, "vmax": big}
    im = ax.contourf(x, y, z, levels=levels, extend="both", alpha=0.85, **kw)
    cs = ax.contour(x, y, z, levels=im.levels, colors=ink, linewidths=0.7, alpha=0.7)
    # the fill keeps its own light surface, so labels stay dark on either theme
    for t in ax.clabel(cs, im.levels[1::max(2, len(im.levels) // 4)], fontsize=7.5, fmt="%.3g"):
        t.set_bbox({"facecolor": plt.rcParams["axes.facecolor"], "alpha": 0.6,
                    "edgecolor": "none", "pad": 0.8})
    fig.colorbar(im, ax=ax, shrink=0.85, label=label)


def _landscape(fig, sp, cmap):
    ink, paper = _ink()
    ax = fig.add_subplot(111)
    e = sp.extras
    ok, ans, better = e["allowed"], e["answer"], e["better"]
    ring = {"edgecolors": paper, "linewidths": 1.6, "zorder": 6}
    if sp.z is None:
        y = np.where(np.isfinite(sp.y), sp.y, np.nan)
        ax.plot(sp.x, np.where(ok, y, np.nan), color=BLUE, lw=2)
        if not ok.all():
            ax.plot(sp.x, np.where(ok, np.nan, y), color=GREY, lw=1.2, ls=":")
            ax.fill_between(sp.x, 0, 1, where=~ok, transform=ax.get_xaxis_transform(),
                            color=GREY, alpha=0.18, lw=0, step="mid",
                            label="breaks a constraint, or undefined")
        if "probes" in e:
            ax.scatter(*e["probes"], marker="|", s=90, color=ink, zorder=5,
                       label="outward probes: none rises")
        ax.scatter(*ans, s=80, color=BLUE, label="the answer", **ring)
        # the allowed points set the scale: a forbidden or exploding stretch
        # must not flatten the curve the answer sits on
        seen = np.append(y[ok & np.isfinite(y)], ans[-1])
        lo, hi = float(seen.min()), float(seen.max())
        q1, q3 = np.percentile(seen, [25, 75])
        if e["better_word"] == "lower" and q3 > ans[-1]:
            hi = min(hi, ans[-1] + 4 * (q3 - ans[-1]))
        if e["better_word"] == "higher" and q1 < ans[-1]:
            lo = max(lo, ans[-1] - 4 * (ans[-1] - q1))
        pad = 0.06 * (hi - lo) or 1.0
        ax.set_ylim(lo - pad, hi + pad)
        if better:
            ax.scatter(*better, s=80, marker="D", color=ORANGE,
                       label=f"{e['better_word']} than the answer", **ring)
        ax.legend(fontsize=8, frameon=False)
        _quiet(ax)
    else:
        z = np.where(ok & np.isfinite(sp.z), sp.z, np.nan)
        z = z - ans[-1]         # differences keep their digits in the labels
        _isolines(fig, ax, sp.x, sp.y, z, _rings(z, e["better_word"] == "lower"),
                  cmap, "objective, less its value at the answer")
        if not ok.all():
            ax.contourf(sp.x, sp.y, (~ok).astype(float), levels=[0.5, 1.5],
                        colors=[GREY], alpha=0.45, hatches=["//"])
            ax.fill([], [], color=GREY, alpha=0.45, hatch="//",
                    label="breaks a constraint, or undefined")
        if e["inside"]:
            ax.scatter(*ans[:2], s=90, color=BLUE, label="the answer", **ring)
        if better:
            ax.scatter(*better[:2], s=80, marker="D", color=ORANGE,
                       label=f"{e['better_word']} than the answer", **ring)
        ax.legend(fontsize=8, loc="upper right", framealpha=0.85)
    ax.set_xlabel(sp.xlabel)
    ax.set_ylabel(sp.ylabel)


def _contour(fig, sp, cmap):
    ink, _ = _ink()
    ax = fig.add_subplot(111)
    _isolines(fig, ax, sp.x, sp.y, sp.z, None, cmap, "")
    if "arrows" in sp.extras:
        gx, gy, u, v = sp.extras["arrows"]
        big = float(np.nanmax(np.hypot(u, v))) or 1.0
        ax.quiver(gx, gy, u, v, color=ink, alpha=0.8, width=0.0035, pivot="mid",
                  angles="xy", scale_units="width", scale=big * len(gx) / 1.4)
    ax.set_xlabel(sp.xlabel)
    ax.set_ylabel(sp.ylabel)
    w, h = np.ptp(sp.x), np.ptp(sp.y)
    if 0.4 <= w / h <= 2.5:
        ax.set_aspect("equal")


def _signed_points(ax, x, y, floor):
    neg = y < -floor
    ax.scatter(x[~neg], y[~neg], s=34, color=BLUE, zorder=3,
               label="positive" if neg.any() else None)
    if neg.any():
        ax.scatter(x[neg], y[neg], s=44, marker="v", color=ORANGE, zorder=3,
                   label="negative")
        ax.legend(fontsize=8, frameon=False)


def _spectrum(fig, sp, cmap):
    ink, _ = _ink()
    e, x, y = sp.extras, sp.x, sp.y
    if e["what"] == "levels":
        ax = fig.add_subplot(111)
        ax.hlines(y, 0.0, 1.0, color=BLUE, lw=2)
        near = -np.inf
        room = 0.045 * max(float(np.ptp(y)), 1e-300)
        runs = {i: m for i, m in e["degenerate"]}
        for i, v in enumerate(y):
            if v - near < room and i:
                continue
            near = v
            ax.text(1.02, v, f"{i + 1}: {v:.6g}" + (f"  (x{runs[i]})" if i in runs else ""),
                    va="center", fontsize=8)
        ax.set_xlim(-0.05, 1.35)
        ax.set_xticks([])
        ax.set_ylabel(sp.ylabel)
        _quiet(ax, "y")
        return
    a, b = fig.subplots(1, 2)
    a.axhline(0, color=ink, lw=0.8)
    _signed_points(a, x, y, e["floor"])
    a.set_ylabel(sp.ylabel)
    a.set_title("signed", fontsize=9)
    mag = np.sort(np.abs(y))[::-1]
    seen = mag > 0
    b.semilogy(x[seen], mag[seen], "o-", color=BLUE, ms=4.5, lw=1.2)
    b.set_title("size, largest first (log scale)", fontsize=9)
    b.set_xlabel("rank")
    a.set_xlabel(sp.xlabel)
    for ax in (a, b):
        _quiet(ax)
        if y.size <= 12:
            ax.set_xticks(x)


def _resid(fig, sp, cmap):
    ink, _ = _ink()
    e = sp.extras
    con, have = e["constraints"], sp.y is not None
    axs = np.atleast_1d(fig.subplots(1, 2 * have + (con is not None)))
    if have:
        s, v, out = e["stats"], sp.y, e["outliers"]
        flat = v.ravel()
        ax = axs[0]
        good = flat[np.isfinite(flat)]
        ax.hist(good, bins=min(60, max(8, int(np.sqrt(good.size) * 1.5))),
                color=BLUE, edgecolor=_ink()[1], linewidth=0.8)
        ax.axvspan(s["q1"], s["q3"], color=GREY, alpha=0.25, lw=0, label="middle half")
        ax.axvline(s["median"], color=ink, lw=1.2, label="median")
        if e["residual"]:
            ax.axvline(0, color=ink, lw=1.2, ls="--", label="zero")
        if out.size:
            ax.plot(flat[out], np.full(out.size, 0.015), "v", color=ORANGE, ms=6,
                    transform=ax.get_xaxis_transform(), label=f"{out.size} outlier" + "s" * (out.size != 1))
        ax.set_xlabel(sp.xlabel)
        ax.set_ylabel("count")
        ax.locator_params(axis="x", nbins=6)
        ax.ticklabel_format(axis="x", scilimits=(-3, 4))
        ax.legend(fontsize=8, frameon=False)
        _quiet(ax, "y")
        ax = axs[1]
        if v.ndim == 2 and min(v.shape) > 2:
            # an image's leftovers are an image: structure shows as shapes
            big = float(np.nanpercentile(np.abs(v), 99.5)) or 1.0
            kw = ({"cmap": "RdBu_r", "vmin": -big, "vmax": big} if e["residual"]
                  else {"cmap": cmap or "Blues"})
            im = ax.imshow(v, origin="lower", aspect="auto", **kw)
            fig.colorbar(im, ax=ax, shrink=0.85)
            ax.set_xlabel("j")
            ax.set_ylabel("i")
        else:
            i = np.arange(flat.size)
            ax.axhspan(s["q1"], s["q3"], color=GREY, alpha=0.25, lw=0)
            ax.axhline(0 if e["residual"] else s["median"], color=ink, lw=1)
            keep = np.ones(flat.size, bool)
            keep[out] = False
            ax.plot(i[keep], flat[keep], "o", color=BLUE, ms=3 if flat.size > 200 else 4.5)
            ax.plot(i[out], flat[out], "v", color=ORANGE, ms=6)
            ax.set_xlabel("index")
            _quiet(ax, "y")
        ax.set_title("in order", fontsize=9)
    if con is not None:
        ax = axs[-1]
        ax.axhline(0, color=ink, lw=1)
        eq, g = con["eq"], con["ineq"]
        many = g.size > 400
        if many:                        # a cloud says nothing; a sorted curve does
            g = np.sort(g)[::-1]
        if eq.size:
            ax.plot(np.arange(eq.size), eq, "s", color=GREY, ms=5, label="equalities (= 0)")
        if g.size:
            i, hot = eq.size + np.arange(g.size), g > -1e-4
            if not hot.all():
                ax.plot(i[~hot], g[~hot], "o", color=BLUE, ms=4.5,
                        label="slack (below 0)")
            if hot.any():
                ax.plot(i[hot], g[hot], "v", color=ORANGE, ms=6, label="tight (at 0)")
        a, b = ax.get_ylim()            # rounding is not a violation: keep 0 at 0
        ax.set_ylim(min(a, -1e-3), max(b, 1e-3))
        ax.xaxis.get_major_locator().set_params(integer=True)
        ax.set_title("constraints", fontsize=9)
        ax.set_xlabel("constraint, tightest first" if many else "constraint")
        ax.legend(fontsize=8, frameon=False)
        _quiet(ax, "y")


def _facing(at):
    """(elevation, azimuth) that looks along a cloud's thin direction, when it
    has one: a flat cloverleaf is seen from above, not edge on."""
    var = at.var(axis=0)
    thin = int(np.argmin(var))
    if var[thin] > 0.6 * np.median(var):
        return 16, -60
    return [(16, -20), (16, -70), (52, -40)][thin]


def _cloud(fig, sp, cmap):
    import matplotlib.pyplot as plt
    from matplotlib.colors import to_rgb
    dark = sum(to_rgb(plt.rcParams["figure.facecolor"])) < 1.5
    halo, core = ((("#3fa7e0", "#ff4d5a"), ("#9bd8ff", "#ffa0a0")) if dark
                  else (("#2a6f97", "#c1121f"), ("#174a68", "#8c0d18")))
    panels = sp.extras["panels"]
    # one scale for every panel, so their sizes compare
    r = max(float(np.quantile(np.abs(q["at"] - q["centre"]), 0.995)) for q in panels)
    for k, q in enumerate(panels):
        ax = fig.add_subplot(1, len(panels), k + 1, projection="3d")
        at, pos, mid = q["at"], q["positive"], q["core"]
        ax.scatter(*at.T, c=np.where(pos, *halo), s=3.4,
                   alpha=0.75 if dark else 0.5, linewidths=0)
        ax.scatter(*at[mid].T, c=np.where(pos[mid], *core), s=4.4,
                   alpha=0.6 if dark else 0.75, linewidths=0)
        for lim, c in zip((ax.set_xlim, ax.set_ylim, ax.set_zlim), q["centre"]):
            lim(c - r, c + r)
        ax.set_box_aspect((1, 1, 1), zoom=1.3)
        ax.set_axis_off()
        ax.view_init(*_facing(at))
        ax.set_title(q["label"], y=-0.05, fontsize=12).set_parse_math(False)


def draw_view(sp, fig=None, cmap=None):
    import matplotlib.pyplot as plt
    wide = {"spectrum": 9.0, "resid": 10.5}.get(sp.kind, 7.2)
    if sp.kind == "spectrum" and sp.extras["what"] == "levels":
        wide = 6.0
    if sp.kind == "resid" and (sp.y is None) != (sp.extras["constraints"] is None):
        wide = 6.6 if sp.y is None else 9.0
    if sp.kind == "cloud":
        wide = max(5.5, 4.3 * len(sp.extras["panels"]))
    fig = fig or plt.figure(figsize=(wide, 4.9))
    {"landscape": _landscape, "contour": _contour, "spectrum": _spectrum,
     "resid": _resid, "cloud": _cloud}[sp.kind](fig, sp, cmap)
    chars = int(wide * 12)
    title = "\n".join("\n".join(textwrap.wrap(ln, chars)) or ln
                      for ln in sp.title.splitlines())
    head = fig.suptitle(title, fontsize=9)
    head.set_parse_math(False)
    for ax in fig.axes:
        ax.xaxis.label.set_parse_math(False)
    if sp.kind == "cloud":              # no ticks to make room for
        fig.subplots_adjust(left=0, right=1, top=0.87, bottom=0.06, wspace=0)
        return fig
    fig.tight_layout()
    return fig
