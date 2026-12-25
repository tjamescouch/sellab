"""Verifying hardware, lab 02 driver: the reference is not the truth.

The filter of lab 00, written four times by hand:
  round_once.v   products summed at full width, rounded once at the end
  truncate.v     the same, with the rounding left out
  typo.v         round_once with one tap mistyped: 145 for 154
  one_late.v     round_once with one more register on the output

`sel2rtl golden` builds the program as the reference and holds each
module to it, on the lab's stream and on the same stream one sixteenth
as loud. The driver records the worst difference from the reference in
each case, and which modules a tolerance of 0, 2 and 4 LSB accepts.
It also runs each module itself and measures how far it is from sel's
float answer, which is what the reference was checked against.

Reads:  handouts/ next to this script (fir.sel, fir.json, fir_data.npz
        and the four modules).
Writes, into the output folder:
  golden.txt          what `sel2rtl golden` printed for each case
  golden_runs.npz     for the figures
  summary.md          the results tables

The expected results below are pinned. If the tools change them, this
script fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab02_golden.py [output_dir]
Needs: sel2rtl importable, Icarus Verilog, numpy. About a minute.
"""
import pathlib
import re
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).parent / "handouts"
MODULES = ["round_once", "truncate", "typo", "one_late"]
LSB = 1.0 / 1024

# Pinned, per module: worst difference from the reference in LSB on the
# lab's stream and on the quiet one, and its worst distance from sel's
# float answer on the lab's stream (two places; one_late is not measured).
EXPECTED = {
    "round_once": (2, 2, "1.63"),
    "truncate": (3, 3, "2.24"),
    "typo": (10, 2, "8.89"),
    "one_late": (316, 20, ""),
}
# Pinned: the reference's worst distance from the float answer, in LSB;
# one_late's worst difference when the bench is told it answers a clock late;
# and the modules a tolerance of 2 LSB accepts on the lab's and the quiet stream.
EXPECTED_REST = ("2.64", 2, ("round_once",), ("round_once", "typo"))


def sel2rtl(*args):
    r = subprocess.run([sys.executable, "-m", "sel2rtl"] + [str(a) for a in args], capture_output=True, text=True)
    return r.returncode, r.stdout


def golden(module, data, out, tolerance=0, latency=0):
    """Hold a module to the program: (accepted, worst difference in LSB, what was printed)."""
    code, said = sel2rtl("golden", HERE / "fir.sel", "--dut", HERE / f"{module}.v", "--top", "my_fir", "--port", "x=din", "--port", "y=dout",
                         "--tolerance", tolerance, "--latency", latency, "--data", data, "--out", out)
    worst = re.search(r"worst difference (\d+) LSB", said)
    assert worst and code in (0, 1), said
    return code == 0, int(worst.group(1)), said.replace(str(out) + "/", "out/").replace(str(HERE) + "/", "handouts/")


def output_of(module, bench, work):
    """Run a hand-written module in the build's own testbench: its output word at every step."""
    wired = bench.replace("fir8 dut(.clk(clk), .rst(rst), .in_x(f_x), .r_y(o_y));", "my_fir dut(.clk(clk), .rst(rst), .din(f_x), .dout(o_y));")
    assert wired != bench
    (work / "w.v").write_text((HERE / f"{module}.v").read_text() + wired)
    c = subprocess.run(["iverilog", "-o", str(work / "w.vvp"), str(work / "w.v")], capture_output=True, text=True)
    assert c.returncode == 0, c.stderr
    said = subprocess.run(["vvp", str(work / "w.vvp")], capture_output=True, text=True).stdout
    return np.array([int(v) for v in re.findall(r"STEP \d+: y=(-?\d+)", said)], dtype=float)


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab02_out")
    work = out / "work"
    work.mkdir(parents=True, exist_ok=True)
    data = np.load(HERE / "fir_data.npz")
    np.savez(work / "quiet.npz", x=data["x"] / 16, target=data["target"] / 16)
    streams = {"the lab's stream": HERE / "fir_data.npz", "one sixteenth as loud": work / "quiet.npz"}

    # the reference and the float answer, per stream; and each module's own output
    reference, floats, outputs = {}, {}, {}
    for name, path in streams.items():
        key = "loud" if path.name == "fir_data.npz" else "quiet"
        code, said = sel2rtl("build", HERE / "fir.sel", "--data", path, "--out", work / key)
        assert code == 0, said
        traces = np.load(work / key / "fir8_traces.npz", allow_pickle=True)
        reference[name] = np.asarray(traces["y"], float)[1:] / LSB          # entry 0 is the value before the first clock
        floats[name] = np.asarray(traces["float.y"], float)[1:] / LSB
        bench = (work / key / "fir8_tb.v").read_text().replace("if ((t & 63) == 0) $display", "if (1) $display")
        for module in MODULES[:3]:
            outputs[(module, name)] = output_of(module, bench, work)
    loud, quiet = streams
    reference_off = float(np.abs(reference[loud] - floats[loud]).max())
    print(f"the reference is at most {reference_off:.2f} LSB from sel's float answer on the lab's stream")

    got, log, accepted_at = {}, [], {tol: {name: [] for name in streams} for tol in (0, 2, 4)}
    for module in MODULES:
        worst = {}
        for name, path in streams.items():
            _, worst[name], said = golden(module, path, work / "g")
            log.append(f"== {module}.v, {name}, bit-exact\n{said}")
            if module != "one_late":
                assert worst[name] == int(np.abs(outputs[(module, name)] - reference[name]).max()), "the driver's run of the module disagrees with golden's"
            for tol in accepted_at:
                ok, _, _ = golden(module, path, work / "g", tolerance=tol)
                assert ok == (worst[name] <= tol)
                if ok:
                    accepted_at[tol][name].append(module)
        off = "" if module == "one_late" else f"{np.abs(outputs[(module, loud)] - floats[loud]).max():.2f}"
        got[module] = (worst[loud], worst[quiet], off)
        print(f"{module:11s} worst difference from the reference: {worst[loud]:3d} LSB on the lab's stream, {worst[quiet]:3d} LSB on the quiet one"
              + (f"; from the float answer: {off} LSB" if off else ""))
    ok, late_worst, said = golden("one_late", streams[loud], work / "g", tolerance=2, latency=1)
    log.append(f"== one_late.v, the lab's stream, tolerance 2, --latency 1\n{said}")
    assert ok
    print(f"one_late, told it answers one clock late: worst difference {late_worst} LSB")
    for tol in accepted_at:
        print(f"tolerance {tol}: accepted on the lab's stream {accepted_at[tol][loud]}; on the quiet one {accepted_at[tol][quiet]}")
    rest = (f"{reference_off:.2f}", late_worst, tuple(accepted_at[2][loud]), tuple(accepted_at[2][quiet]))
    (out / "golden.txt").write_text("\n".join(log))

    assert got == EXPECTED, got
    assert rest == EXPECTED_REST, rest
    steps = np.arange(len(reference[loud]), dtype=float)
    np.savez(out / "golden_runs.npz", step=steps,
             reference_from_float=reference[loud] - floats[loud], round_once_from_float=outputs[("round_once", loud)] - floats[loud],
             typo_from_reference_loud=outputs[("typo", loud)] - reference[loud], typo_from_reference_quiet=outputs[("typo", quiet)] - reference[quiet],
             plus2=np.full(2, 2.0), minus2=np.full(2, -2.0), span=np.array([0.0, len(steps) - 1.0]))
    table = ["| Module | Worst difference from the reference, the lab's stream (LSB) | On the quiet stream (LSB) | Worst distance from sel's float answer (LSB) |",
             "|---|---:|---:|---:|", f"| the reference itself | 0 | 0 | {reference_off:.2f} |"]
    table += [f"| `{m}.v` | {g[0]} | {g[1]} | {g[2] or 'not measured'} |" for m, g in got.items()]
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(MODULES)} modules match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
