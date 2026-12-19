"""Stage 3 of selplot: a PlotSpec becomes a matplotlib figure."""
from __future__ import annotations

from ._spec import PlotSpec


def draw(sp: PlotSpec, fig=None, cmap=None):
    import matplotlib.pyplot as plt

    from ._draw_views import VIEWS, draw_view
    if sp.kind in VIEWS:
        fig = draw_view(sp, fig, cmap)
        if sp.warn:
            stamp(fig, sp.warn)
        return fig
    if sp.kind == "surface":
        fig = fig or plt.figure(figsize=(7, 5))
        ax = fig.add_subplot(111, projection="3d")
        X, Y = __import__("numpy").meshgrid(sp.x, sp.y)
        ax.plot_surface(X, Y, sp.z, cmap=cmap or "viridis", linewidth=0,
                        antialiased=True)
    else:
        fig = fig or plt.figure(figsize=(7, 4.5))
        ax = fig.add_subplot(111)
        if sp.kind == "line":
            if sp.extras.get("steps"):
                ax.plot(sp.x, sp.y, "o-", ms=4)
            else:
                ax.plot(sp.x, sp.y)
            ax.grid(True, alpha=0.3)
        elif sp.kind == "bar":
            ax.bar(sp.x, sp.y, color="#4878a8")
            ax.set_xticks(sp.x)
            ax.axhline(0.0, color="black", lw=0.8)
            ax.grid(True, axis="y", alpha=0.3)
        elif sp.kind == "paths":
            lines = sp.extras["lines"]
            style = "o-" if len(lines) == 1 else "-"
            for ln in lines:
                ax.plot(ln[:, 0], ln[:, 1], style, lw=1.2, ms=3, alpha=0.85)
            ax.set_aspect("equal")
            ax.grid(True, alpha=0.3)
        elif sp.kind == "heatmap":
            # index-drawn images keep square pixels (a round phantom
            # draws round); domain extents keep auto, their units differ
            ext = sp.extras.get("extent")
            im = ax.imshow(sp.z, aspect="equal" if ext is None else "auto",
                           cmap=cmap or "viridis", origin="lower", extent=ext)
            fig.colorbar(im, ax=ax)
        elif sp.kind == "text":
            ax.axis("off")
            ax.text(0.5, 0.5, sp.text, ha="center", va="center", fontsize=18)
        else:
            raise ValueError(f"unknown plot kind '{sp.kind}'")
    ax.set_xlabel(sp.xlabel)
    ax.set_ylabel(sp.ylabel)
    import textwrap
    title = "\n".join(
        "\n".join(textwrap.wrap(ln, 84)) or ln for ln in sp.title.splitlines()
    )
    ax.set_title(title, fontsize=9)
    # a sel expression in a title may hold '$' ($int...): never TeX
    ax.title.set_parse_math(False)
    fig.tight_layout()
    if sp.warn:
        stamp(fig, sp.warn)
    return fig


def stamp(fig, text):
    """A warning along the bottom of a figure, in a strip of its own: every
    axes is squeezed upward until its tick labels clear the line. Call it
    after tight_layout, which takes the strip back. A figure carries one
    stamp; stamping again only restores the strip."""
    mark = next((t for t in fig.texts if t.get_gid() == "selplot-stamp"), None)
    if mark is None:
        mark = fig.text(0.5, 0.01, text, ha="center", va="bottom", fontsize=9,
                        color="crimson", fontweight="bold",
                        gid="selplot-stamp")
    fig.canvas.draw()
    to_fig = fig.transFigure.inverted()
    top = mark.get_window_extent().transformed(to_fig).y1 + 0.01
    for _ in range(4):           # labels keep their size as the axes shrink
        boxes = [ax.get_tightbbox() for ax in fig.axes]
        low = min((b.transformed(to_fig).y0 for b in boxes if b is not None),
                  default=1.0)
        if low >= top:
            break
        lift = (top - low) / max(1.0 - low, 0.1)
        for ax in fig.axes:
            p = ax.get_position(original=True)
            ax.set_position([p.x0, lift + p.y0 * (1.0 - lift),
                             p.width, p.height * (1.0 - lift)])
        fig.canvas.draw()
