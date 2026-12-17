"""selplot: witness -> picture, in three testable stages.

inspect (what is in the witness and which part is the subject), spec
(a plain data object naming the plot, no matplotlib), draw (matplotlib).
"""

__all__ = ["describe", "plot"]


def describe(w, subject=None):
    """What plot(w) would draw, and why: the chosen subject, its domain,
    the plot kind, and the evidence line (objective, convergence)."""
    raise NotImplementedError("build order step 2")


def plot(w, subject=None, **domains):
    """Draw the witness's picture. With a subject name, draw that; with a
    sel expression string and keyword domains, sample and draw it."""
    raise NotImplementedError("build order step 3")
