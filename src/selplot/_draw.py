"""Stage 3 of selplot: a PlotSpec becomes a matplotlib figure."""
from __future__ import annotations

from ._spec import PlotSpec


def draw(sp: PlotSpec, fig=None, cmap=None):
    import matplotlib.pyplot as plt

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
    if sp.warn:
        fig.text(0.5, 0.01, sp.warn, ha="center", color="crimson",
                 fontsize=11, fontweight="bold")
    fig.tight_layout()
    return fig
