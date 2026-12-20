"""Entry point: `python -m sellab` or the `sellab` script."""
from __future__ import annotations

import os
import sys

CLI_USAGE = """\
usage: sellab [-h | --help] [-V | --version] [FILE.sel ...]

Interactive REPL and matplotlib viewer for Selection Calculus (sel).
Any FILE.sel arguments are loaded into the session before the prompt opens.

options:
  -h, --help       show this help message and exit
  -V, --version    show sellab's version and exit

inside the REPL:
  type a selection definition, then its name to solve and plot
  :help            list all REPL commands (:plot, :follow, :refine, :landscape, ...)
  :quit            exit (or press Ctrl-D / Ctrl-C at the prompt; Ctrl-C stops a solve)
"""


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]

    files: list[str] = []
    end_opts = False
    for arg in argv:
        if not end_opts and arg == "--":
            end_opts = True
            continue
        if not end_opts and arg in ("-h", "--help"):
            print(CLI_USAGE, end="")
            return 0
        if not end_opts and arg in ("-V", "--version"):
            from . import __version__
            print(f"sellab {__version__}")
            return 0
        if not end_opts and arg.startswith("-") and arg != "-":
            print(f"sellab: unknown option '{arg}' (try 'sellab --help')",
                  file=sys.stderr)
            return 2
        files.append(arg)

    from . import __version__  # noqa: F401
    from ._repl import Repl

    repl = Repl()
    for path in files:
        if not os.path.exists(path):
            print(f"sellab: {path}: no such file", file=sys.stderr)
            return 1
        if os.path.isdir(path):
            print(f"sellab: {path}: is a directory", file=sys.stderr)
            return 1
        try:
            repl.command(f":load {path}")
        except Exception as err:
            msg = Repl._err_text(err).splitlines()[0]
            print(f"sellab: {path}: {msg}", file=sys.stderr)
            return 1

    try:
        repl.loop()
    except SystemExit:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
