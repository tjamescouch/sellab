"""selplot: witness -> picture, in three testable stages.

inspect (what is in the witness and which part is the subject), spec
(a plain data object naming the plot, no matplotlib), draw (matplotlib).
"""

from ._draw import draw
from ._inspect import Description, Evidence, Subject, describe, inspect
from ._spec import PlotSpec, expr_spec, sel_lambda, spec
from ._views import (cloud_spec, contour_spec, hist_spec, landscape_spec, resid_spec,
                     spectrum_spec)

__all__ = ["describe", "inspect", "plot", "spec", "expr_spec", "sel_lambda", "draw",
           "landscape_spec", "contour_spec", "cloud_spec", "spectrum_spec", "resid_spec", "hist_spec",
           "Description", "Evidence", "Subject", "PlotSpec"]


def _is_witness(obj) -> bool:
    return hasattr(obj, "values") and hasattr(obj, "converged")


def plot(target, subject=None, show=True, cmap=None, **domains):
    """The one-liner. plot(w) draws the witness's picture; plot(w, "v")
    draws that subject; plot(w, "g(r) / r", r=(0.02, 1)) samples and
    draws any sel expression in the witness's scope (where-helpers
    visible); a program works there too, seeing published solutions."""
    if domains:
        if subject is None:
            raise ValueError("expression plots need the expression string")
        sp = expr_spec(target, subject, **domains)
    elif _is_witness(target):
        sp = spec(target, subject)
    else:
        raise TypeError("plot takes a witness, or a witness/program with "
                        "an expression and one domain, e.g. r=(0.02, 1)")
    fig = draw(sp, cmap=cmap)
    if show:
        import matplotlib
        import matplotlib.pyplot as plt
        if "agg" not in matplotlib.get_backend().lower():
            plt.show(block=False)
            plt.pause(0.05)
    return fig
