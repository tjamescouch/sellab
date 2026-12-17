"""Entry point: `python -m sellab` or the `sellab` script."""
import sys


def main() -> int:
    from ._repl import Repl
    repl = Repl()
    for arg in sys.argv[1:]:
        repl.command(f":load {arg}")
    try:
        repl.loop()
    except SystemExit:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
