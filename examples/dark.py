"""Four dark figures, each drawn by one REPL command and nothing else.

    python examples/dark.py [folder]        # default: docs/dark

Every line below can be pasted into `python -m sellab`. The line after `=>`
is what the command prints; tests/test_dark.py holds the session to it."""
import contextlib
import io
import sys
from pathlib import Path

SESSIONS = {
    "landscape": r"""
:dark
:cmap magma
V(x, y) = 0.08 * (x^2 + y^2) + 0.45 * sin(2.1 * x) * cos(2.1 * y) - 1.6 * exp(-((x - 1.2)^2 + (y - 0.9)^2)) - 1.4 * exp(-((x + 1.3)^2 + (y - 1.0)^2)) - 1.3 * exp(-((x - 0.2)^2 + (y + 1.4)^2)) + 0.55 * cos(1.7 * sqrt(x^2 + y^2 + 0.2))
well = @[x, y] V(x, y)
well via lbfgs start x: 1.0, y: 0.8
:landscape well ; -3..3, -3..3
=> nothing lower than the answer in this window
""",
    "contour": r"""
:dark
:cmap inferno
V(x, y) = 0.08 * (x^2 + y^2) + 0.45 * sin(2.1 * x) * cos(2.1 * y) - 1.6 * exp(-((x - 1.2)^2 + (y - 0.9)^2)) - 1.4 * exp(-((x + 1.3)^2 + (y - 1.0)^2)) - 1.3 * exp(-((x - 0.2)^2 + (y + 1.4)^2)) + 0.55 * cos(1.7 * sqrt(x^2 + y^2 + 0.2))
:contour V(x, y) ; x=-3..3, y=-3..3 arrows
=> V(x, y): from -2.0666 at (1.1, 1.1) to 2.1348 at (-2.35, -3)
""",
    "spectrum": r"""
:dark
n = 16
idx = linspace(0, n - 1, n)
K[i, j] = (2.0 + 0.6 * cos(2 * pi * idx[i] / n)) * (idx[i] = idx[j]) - (abs(idx[i] - idx[j]) = 1) - 0.5 * (abs(idx[i] - idx[j]) = n - 1) - 0.15 * cos(0.7 * (idx[i] + idx[j]))
:spectrum K
=> 16 eigenvalues from -0.8791 to 4.227; 2 negative; condition number 16.6
""",
    "resid": r"""
:dark
t = linspace(0.0, 12.0, 160)
y[i] = exp(-0.18 * t[i]) * cos(2.6 * t[i]) + 0.42 * exp(-0.12 * t[i]) * sin(5.1 * t[i]) + 0.04 * sin(17.0 * t[i])
yhat(a, b, d, w)[i] = exp(-d * t[i]) * (a * cos(w * t[i]) + b * sin(w * t[i]))
chirp = @[a, b, d, w] +[i] (y[i] - yhat(a, b, d, w)[i])^2
chirp via lbfgs start a: 1.0, b: 0.0, d: 0.15, w: 2.5
:resid chirp
=> y[i] - yhat(a, b, d, w)[i]: 160 values, median 0.00794, middle half -0.121 to 0.136, RMS 0.167, 0 outliers
""",
}


def play(text: str, save: Path | None = None) -> tuple[str, str]:
    """(what the last command printed, what the recipe says it prints)."""
    from sellab._repl import Repl

    *lines, want = text.strip().splitlines()
    r = Repl()
    for line in lines:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            r.handle(line)
    if save:
        r.handle(f":save {save}")
    return out.getvalue().strip().splitlines()[-1], want.removeprefix("=> ")


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent.parent / "docs" / "dark"
    out.mkdir(parents=True, exist_ok=True)
    for name, text in SESSIONS.items():
        said, want = play(text, out / f"{name}.png")
        print(f"{name}: {said}")
        if said != want:
            sys.exit(f"{name}: expected {want}")


if __name__ == "__main__":
    import matplotlib
    matplotlib.use("Agg")
    main()
