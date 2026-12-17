"""sellab: a session layer over sel.Program.

One definition per name (redefining replaces), witnesses cached until a
dependency changes, solves on reference rather than on definition, and
selplot drawing the result.
"""

__all__ = ["Session"]


class Session:
    """A live sel program built line by line. Not implemented yet
    (build order step 4): the shape is recorded in the README."""

    def __init__(self, data=None, config=None):
        raise NotImplementedError("build order step 4")
