"""sellab: a session layer and REPL over sel.Program.

One definition per name (redefining replaces, keeping its position),
witnesses cached until the program changes, solves on reference rather
than on definition, selplot drawing the result.
"""

from ._repl import Repl
from ._session import Session

__all__ = ["Session", "Repl"]
