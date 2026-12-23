"""SEL lab 00 driver: one Rosenbrock program, ten fixed-point formats.

Builds the same recurrence at each format with sel2rtl's slice compiler and
records what the build said: refused (and why), or built, with its measured
error against the float run, any stalled registers, and any growing error.

Writes, into the output folder:
  rosen.sel                the source the students read
  <name>.report.txt        one plain-text report per format (the handout)
  <name>_traces.npz        scaled fixed-point and float traces per built format
                           (index 0 = initial value, length CLOCKS + 1)
  summary.md               the results table

The expected results below are pinned. If the compiler changes them, this
script fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab00_rosenbrock.py [output_dir]
Needs: sel2rtl importable (pip install -e . in a checkout), or run from a
       checkout root so that ./src is found.
"""
import contextlib
import io
import json
import pathlib
import sys

try:
    from sel2rtl import slice as sl
except ImportError:
    sys.path.insert(0, str(pathlib.Path.cwd() / "src"))
    from sel2rtl import slice as sl

ROSEN = """N = 4000

rosen(d) = x
  where x[t: 0..N] = x[t-1] - 0.008 * (0.0 * d[t-1] - 2 * (1 - x[t-1]) - 40 * x[t-1] * (y[t-1] - x[t-1] * x[t-1]))
        y[t: 0..N] = y[t-1] - 0.008 * (0.0 * d[t-1] + 20 * (y[t-1] - x[t-1] * x[t-1]))
        x[0] = -1
        y[0] = 1
"""

CLOCKS = 4000
BOUND = 0.05

# (width, fraction, where it is used in the lab)
FORMATS = [
    (16, 10, "in class"),
    (16, 8, "in class"),
    (20, 12, "in class"),
    (24, 16, "in class"),
    (28, 20, "in class, predicted first"),
    (32, 24, "in class"),
    (20, 13, "exit ticket"),
    (24, 17, "hand-back"),
    (34, 26, "hand-back"),
    (36, 28, "hand-back"),
]

# Pinned results: "refused" with a phrase from the message, or the clock at
# which x last changes (None = x never stalls within the run).
EXPECTED = {
    (16, 10): ("refused", "does not fit"),
    (16, 8): ("refused", "drifts"),
    (20, 12): ("built", 919),
    (24, 16): ("built", 1786),
    (28, 20): ("built", 2666),
    (32, 24): ("built", 3545),
    (20, 13): ("built", 1129),
    (24, 17): ("built", 2005),
    (34, 26): ("built", 3985),
    (36, 28): ("built", None),
}


def qname(w, f):
    return f"Q{w - f}.{f}"


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab00_out")
    out.mkdir(parents=True, exist_ok=True)
    src = out / "rosen.sel"
    src.write_text(ROSEN)
    rows = []
    for w, f, use in FORMATS:
        name = f"rosen_q{w - f}_{f}"
        sc = {"name": name, "function": "rosen", "streams": ["d"],
              "format": {"width": w, "fraction": f},
              "float_check": {"call": "rosen(d)", "register": "x", "max_error": BOUND}}
        lines = [f"build: {name}", f"format: {qname(w, f)} ({w} bits, {f} fraction bits)",
                 f"float check: register x, max_error {BOUND}", f"clocks: {CLOCKS}", ""]
        said = io.StringIO()
        kind, want = EXPECTED[(w, f)]
        try:
            with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
                rep = sl.build(src, sc, out, {"d": [0.0] * CLOCKS})
        except Exception as e:  # a refusal is a result
            msg = str(e)
            lines += ["result: REFUSED", f"message: {msg}"]
            assert kind == "refused" and want in msg, (qname(w, f), msg)
            rows.append((qname(w, f), w, f"2^-{f}", "refused", msg.split(";")[0], "", "", use))
        else:
            st = rep.get("stalled", {})
            growing = sorted(rep.get("error_trend", {}).get("growing", {}))
            x_clock = st.get("x", {}).get("last_change_clock")
            assert kind == "built" and x_clock == want, (qname(w, f), x_clock, want)
            lines += ["result: built",
                      f"max_error_vs_sel: {rep['max_error_vs_sel']:.6g}  (bound {rep['error_bound']})",
                      "max_error_vs_float: " + json.dumps(
                          {k: float(f"{v:.6g}") for k, v in rep["max_error_vs_float"].items()}),
                      "stalled: " + (json.dumps({k: v["last_change_clock"] for k, v in st.items()})
                                     if st else "none"),
                      "growing: " + (", ".join(growing) if growing else "none"), "", "notes:"]
            notes = [ln for ln in said.getvalue().splitlines()
                     if ln.startswith("note:") and "18x18" not in ln]
            lines += notes if notes else ["(none)"]
            rows.append((qname(w, f), w, f"2^-{f}", "built", f"{rep['max_error_vs_sel']:.2g}",
                         str(x_clock) if x_clock is not None else "never",
                         ", ".join(growing) if growing else "none", use))
        (out / f"{name}.report.txt").write_text("\n".join(lines) + "\n")
        print(f"{qname(w, f):7s} {rows[-1][3]:8s} {rows[-1][4]}")

    table = ["| Format | Bits | LSB | Build | Error vs float in `x`, or refusal | `x` last changes at clock | Growing gap | Used |",
             "|---|---:|---:|---|---|---:|---|---|"]
    for q, w, lsb, res, detail, clock, growing, use in rows:
        table.append(f"| `{q}` | {w} | `{lsb}` | {res} | {detail} | {clock} | {growing} | {use} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} results match the pinned values; reports in {out}/")


if __name__ == "__main__":
    main()
