"""selplot: witness -> picture, in three testable stages.

inspect (what is in the witness and which part is the subject), spec
(a plain data object naming the plot, no matplotlib), draw (matplotlib).
"""

from ._inspect import Description, Evidence, Subject, describe, inspect

__all__ = ["describe", "inspect", "plot", "Description", "Evidence", "Subject"]


def plot(w, subject=None, **domains):
    """Draw the witness's picture. With a subject name, draw that; with a
    sel expression string and keyword domains, sample and draw it."""
    raise NotImplementedError("build order step 3")
