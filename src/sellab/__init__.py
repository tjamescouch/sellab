"""sellab: a session layer and REPL over sel.Program.

One definition per name (redefining replaces, keeping its position),
witnesses cached until the program changes, solves on reference rather
than on definition, selplot drawing the result.
"""

import os as _os

# A REPL re-solves constantly, and profiling showed 7-8 s of every
# re-solve was XLA recompiling programs it had already compiled, with
# identical answers either way. JAX's persistent cache turns that into
# ~0.6 s, so it is on by default; every knob here respects a value the
# user already set.
_os.environ.setdefault(
    "JAX_COMPILATION_CACHE_DIR",
    _os.path.join(_os.path.expanduser("~"), ".cache", "sel", "xla"))
_os.environ.setdefault("JAX_PERSISTENT_CACHE_MIN_COMPILE_TIME_SECS", "0")
_os.environ.setdefault("JAX_PERSISTENT_CACHE_MIN_ENTRY_SIZE_BYTES", "0")
try:
    _os.makedirs(_os.environ["JAX_COMPILATION_CACHE_DIR"], exist_ok=True)
except OSError:
    pass

from importlib.metadata import PackageNotFoundError as _PkgNotFound
from importlib.metadata import version as _pkg_version

from ._data import load as load_data
from ._data import names as loader_names
from ._data import register as register_loader
from ._fixed import FixedRun, FixedSweepResult
from ._repl import Repl
from ._session import Session
from ._traces import load_traces

try:
    __version__ = _pkg_version("sellab")
except _PkgNotFound:
    __version__ = "0.4.0"

__all__ = [
    "__version__",
    "Session",
    "Repl",
    "FixedRun",
    "FixedSweepResult",
    "register_loader",
    "loader_names",
    "load_data",
    "load_traces",
]
