"""Verifying hardware, lab 01 driver: two answers to one file.

Three ways of running the same Verilog: Icarus Verilog as it comes,
Icarus Verilog told the file is SystemVerilog 2012 (-g2012), and
owaveform. The driver runs each of these on:

  * the filter of lab 00 and its generated testbench, printing the
    output at every step, and the same testbench on each of lab 00's
    68 planted faults;
  * a register with a hand-written testbench that changes the input on
    the clock edge the register reads it on, and the same testbench
    with that one line repaired;
  * a counter with a hand-written testbench whose clock starts high,
    and the same testbench with the clock starting low.

For each it records what each run printed and whether the runs agree.

Reads:  handouts/ next to this script (fir.sel, fir.json, fir_data.npz,
        and the hand-written register and counter files), and lab 00's
        driver, for its list of faults.
Writes, into the output folder:
  runs.txt                  what every run printed, for the hand-written files
  two_simulators_runs.npz   for the figures
  summary.md                the results tables

The expected results below are pinned. If the tools change them, this
script fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab01_two_simulators.py [output_dir]
Needs: sel2rtl importable, Icarus Verilog, Node, and owaveform's packages
       (`npm install @owaveform/kernel @owaveform/grammar` in the folder
       you run from, or name that folder in OWAVEFORM_FROM). numpy.
       About 30 seconds.
"""
import pathlib
import re
import subprocess
import sys

import numpy as np

LAB = pathlib.Path(__file__).parent
HERE = LAB / "handouts"
sys.path.insert(0, str(LAB.parent / "lab00-one-pass"))
import lab00_one_pass as lab00                                   # noqa: E402  (the fault list)

RUNS = ["Icarus Verilog", "Icarus Verilog, -g2012", "owaveform"]
HAND = [("register, input changed on the clock edge", "register.v", "register_tb.v"),
        ("register, the one line repaired", "register.v", "register_tb_fixed.v"),
        ("counter, clock starts high", "counter.v", "counter_tb.v"),
        ("counter, clock starts low", "counter.v", "counter_tb_low.v")]

# Pinned: for each hand-written pair, the verdict line of each run.
EXPECTED = {
    "register, input changed on the clock edge": ("REGISTER FAIL: 5 errors", "REGISTER FAIL: 5 errors", "REGISTER OK: q is one clock behind d"),
    "register, the one line repaired": ("REGISTER OK: q is one clock behind d",) * 3,
    "counter, clock starts high": ("COUNTER FAIL: counted 7, want 6", "COUNTER OK: 6 rising edges by time 62", "COUNTER FAIL: counted 7, want 6"),
    "counter, clock starts low": ("COUNTER OK: 6 rising edges by time 62",) * 3,
}
# Pinned: for the generated filter, lines printed and whether the three
# runs printed the same; and of the 68 faults, how many get the same
# verdict and the same output, line for line, from Icarus and owaveform.
EXPECTED_GENERATED = (302, True, 68, 68, 68, 50)


def run(how, files, work):
    """What the Verilog printed, as a list of lines."""
    if how == "owaveform":
        r = subprocess.run(["node", str(LAB / "run_owaveform.mjs")] + [str(f) for f in files], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[-600:]
        return [ln for ln in r.stdout.splitlines() if ln.strip()]
    flags = ["-g2012"] if how.endswith("-g2012") else []
    c = subprocess.run(["iverilog"] + flags + ["-o", str(work / "a.vvp")] + [str(f) for f in files], capture_output=True, text=True)
    assert c.returncode == 0, c.stderr
    said = subprocess.run(["vvp", str(work / "a.vvp")], capture_output=True, text=True).stdout
    return [ln for ln in said.splitlines() if ln.strip() and "$finish called" not in ln]


def versions():
    icarus = subprocess.run(["iverilog", "-V"], capture_output=True, text=True).stdout.splitlines()[0]
    ow = subprocess.run(["node", str(LAB / "run_owaveform.mjs"), "--version"], capture_output=True, text=True)
    assert ow.returncode == 0, "owaveform's packages were not found:\n" + ow.stderr[-400:]
    node = subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip()
    return icarus, f"owaveform {ow.stdout.strip()} on Node {node}"


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab01_out")
    work = out / "work"
    work.mkdir(parents=True, exist_ok=True)
    for v in versions():
        print(v)

    # the generated pair, printing the output at every step
    lab00.build(HERE / "fir_data.npz", work)
    good = (work / "fir8.v").read_text()
    bench = (work / "fir8_tb.v").read_text().replace("if ((t & 63) == 0) $display", "if (1) $display")
    (work / "tb.v").write_text(bench)
    (work / "m.v").write_text(good)
    printed = [run(how, [work / "m.v", work / "tb.v"], work) for how in RUNS]
    assert printed[0][-1] == "RTL OK: 301 steps bit-exact", printed[0][-1]
    same_three = printed[0] == printed[1] == printed[2]
    faults = lab00.plant(good)
    agree_verdict = agree_lines = fails = 0
    for _, _, text in faults:
        (work / "m.v").write_text(text)
        a, b = (run(how, [work / "m.v", work / "tb.v"], work) for how in (RUNS[0], RUNS[2]))
        agree_verdict += a[-1] == b[-1]
        agree_lines += a == b
        fails += a[-1].startswith("RTL FAIL")
    generated = (len(printed[0]), same_three, len(faults), agree_verdict, agree_lines, fails)
    print(f"the generated filter and testbench: {generated[0]} lines printed, the same from all three runs: {same_three}")
    print(f"the same testbench on {len(faults)} planted faults, Icarus against owaveform: the same verdict on {agree_verdict}, "
          f"the same output line for line on {agree_lines}; {fails} of them fail")

    # the hand-written pairs
    got, log, traces = {}, [], {}
    for label, module, tb in HAND:
        verdicts = []
        for how in RUNS:
            lines = run(how, [HERE / module, HERE / tb], work)
            verdicts.append(lines[-1])
            traces[(tb, how)] = np.array([[int(v) for v in ln.split()[1:]] for ln in lines if ln.startswith("TRACE")], dtype=float)
            log.append(f"== {module} + {tb}, {how}\n" + "\n".join(ln for ln in lines if not ln.startswith("TRACE")))
        got[label] = tuple(verdicts)
        print(f"{label}:")
        for how, v in zip(RUNS, verdicts):
            print(f"    {how:24s} {v}")
    (out / "runs.txt").write_text("\n".join(log) + "\n")

    assert got == EXPECTED, got
    assert generated == EXPECTED_GENERATED, generated

    reg_i, reg_o = traces[("register_tb.v", RUNS[0])], traces[("register_tb.v", RUNS[2])]
    assert np.array_equal(reg_i[:, 0], reg_o[:, 0]), "the two runs drove different inputs"
    cnt = {how: traces[("counter_tb.v", how)] for how in RUNS}
    assert np.array_equal(cnt[RUNS[0]], cnt[RUNS[2]]), "Icarus and owaveform count differently when the clock starts high"
    np.savez(out / "two_simulators_runs.npz",
             clock=np.arange(1.0, len(reg_i) + 1), d=reg_i[:, 0], q_icarus=reg_i[:, 1], q_owaveform=reg_o[:, 1],
             time=cnt[RUNS[0]][:, 0], n_default=cnt[RUNS[0]][:, 1], n_2012=cnt[RUNS[1]][:, 1])
    table = ["| Files | " + " | ".join(RUNS) + " |", "|---|---|---|---|"]
    table += [f"| {label} | " + " | ".join(v.split(":")[0] for v in got[label]) + " |" for label, _, _ in HAND]
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(HAND)} hand-written pairs and the generated one match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
