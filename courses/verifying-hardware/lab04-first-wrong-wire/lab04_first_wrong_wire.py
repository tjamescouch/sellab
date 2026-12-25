"""Verifying hardware, lab 04 driver: the first wrong wire.

Each of lab 00's 68 single-edit faults is run beside the unedited module,
under the generated testbench, in owaveform. For every signal in the
module the driver finds the first time its value differs between the
two runs, and then applies one rule:

  a suspect is a signal that goes wrong while everything it is computed
  from is still right.

For a wire that means: none of the signals in its expression has differed
at or before that time. For a register: the signal it loads had not
differed before that clock edge.

The driver reports, for the 50 faults the testbench catches, whether the
suspects are exactly the edited line, how many signals differ by the end
of the run, and how many steps pass between the first wrong wire and the
first MISMATCH the testbench prints. It reports the same for the 18 the
testbench does not catch.

Reads:  handouts/ next to this script (fir.sel, fir.json, fir_data.npz),
        lab 00's driver (its fault list and helpers), first_difference.mjs.
Writes, into the output folder:
  suspects.txt        one entry per fault
  wrong_wire_runs.npz for the figures
  summary.md          the results tables

The expected results below are pinned. If the tools change them, this
script fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab04_first_wrong_wire.py [output_dir]
Needs: sel2rtl importable, Icarus Verilog, Node and owaveform's packages
       (see lab 01), numpy. About 15 seconds.
"""
import json
import pathlib
import re
import subprocess
import sys

import numpy as np

LAB = pathlib.Path(__file__).parent
HERE = LAB / "handouts"
sys.path.insert(0, str(LAB.parent / "lab00-one-pass"))
import lab00_one_pass as lab00                                   # noqa: E402

TOOL = LAB / "first_difference.mjs"
REGISTERS = ("r_y",) + tuple(f"d_x_{k}" for k in range(1, 8))

# Pinned, for the 50 faults the testbench catches: how many had exactly one
# suspect and it was the edited line; how many had the eight registers as
# suspects (the clock edge); the smallest, median and largest number of
# signals that differ by the end; how many are reported by the testbench at
# the step the first wrong wire appears, and the longest wait in steps.
EXPECTED_CAUGHT = (49, 1, 3, 8, 41, 13, 74)
# Pinned, for the 18 it does not catch: how many show no difference on any
# signal; how many show one and have the edited line as the only suspect.
EXPECTED_MISSED = (9, 9)
# Pinned, for the fault "0 -> 1, the constant on r_y": the step at which its
# wire p_1 first differs and the step at which the testbench reports.
EXPECTED_SLOW = (0, 74)


def reads(module):
    """For each wire, the signals in its expression; for each register, the signal it loads."""
    wires, loads = {}, {}
    for line in module.splitlines():
        m = re.match(r"\s*wire signed \[\d+:0\] (\w+) = (.*);", line)
        if m:
            wires[m.group(1)] = set(re.findall(r"\b([a-z_]\w*)\b", re.sub(r"\d+'sd\d+", "", m.group(2))))
        m = re.match(r"\s*(\w+) <= ([a-z_]\w*);", line)
        if m:
            loads[m.group(1)] = m.group(2)
    return wires, loads


def edited_signal(good, edited):
    """The name the edited line assigns, or 'the clock edge'."""
    (a, b), = [(x, y) for x, y in zip(good.splitlines(), edited.splitlines()) if x != y]
    if "always" in a:
        return "the clock edge"
    return re.match(r"\s*(?:wire signed \[\d+:0\] )?(\w+) ", b).group(1)


def step_seen(time):
    """The testbench step whose comparison is the first to come after this time (-1: during reset)."""
    return -1 if time < 15 else int(np.ceil((time - 15) / 10))


def compare(good_file, edited, work, trace=None):
    (work / "edited.v").write_text(edited)
    cmd = ["node", str(TOOL), str(good_file), str(work / "edited.v"), str(work / "tb.v")] + (["--trace", trace] if trace else [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode == 0, "owaveform did not run (see lab 01's setup):\n" + r.stderr[-400:]
    return json.loads(r.stdout)


def suspects(first, wires, loads):
    """Signals that go wrong while everything they are computed from is still right."""
    never = float("inf")
    when = lambda name: first.get("dut." + name, never)
    out = []
    for name, inputs in wires.items():
        if when(name) < never and all(when(i) > when(name) for i in inputs):
            out.append(name)
    for name, source in loads.items():
        if when(name) < never and when(source) >= when(name):
            out.append(name)
    return sorted(set(out))


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab04_out")
    work = out / "work"
    work.mkdir(parents=True, exist_ok=True)
    lab00.HERE = HERE
    lab00.build(HERE / "fir_data.npz", work)
    good = (work / "fir8.v").read_text()
    bench = (work / "fir8_tb.v").read_text()
    (work / "tb.v").write_text(bench)
    wires, loads = reads(good)
    assert len(wires) == 36 and set(loads) == set(REGISTERS), (len(wires), loads)
    assert compare(work / "fir8.v", good, work)["first"] == {}, "the module differs from itself"

    rows, log = [], []
    for number, (kind, what, text) in enumerate(lab00.plant(good), 1):
        verdict, reported, _ = lab00.icarus(text, bench, work)
        first = compare(work / "fir8.v", text, work)["first"]
        assert all(name.startswith("dut.") or name in ("o_y", "errors") for name in first), first
        inside = {k: v for k, v in first.items() if k.startswith("dut.")}
        named = suspects(inside, wires, loads)
        truth = edited_signal(good, text)
        hit = named == [truth] or (truth == "the clock edge" and named == sorted(REGISTERS))
        earliest = step_seen(min(inside.values())) if inside else None
        rows.append(dict(number=number, what=what, caught=verdict == "fails", reported=reported, differ=len(inside), named=named, truth=truth,
                         hit=hit, earliest=earliest))
        log.append(f"{number:2d}  {kind}: {what}\n      the testbench: " + (f"MISMATCH at step {reported}" if verdict == "fails" else "passes")
                   + f"\n      signals that differ by the end: {len(inside)}"
                   + (f"; the first at step {earliest if earliest >= 0 else 'reset'}; suspects: {', '.join(named)}" if inside else ""))
    (out / "suspects.txt").write_text("\n".join(log) + "\n")

    caught = [r for r in rows if r["caught"]]
    missed = [r for r in rows if not r["caught"]]
    waits = np.array([r["reported"] - max(r["earliest"], 0) for r in caught])
    assert (waits >= 0).all(), waits
    counts = np.array([r["differ"] for r in caught])
    got_caught = (sum(r["hit"] and r["truth"] != "the clock edge" for r in caught), sum(r["hit"] and r["truth"] == "the clock edge" for r in caught),
                  int(counts.min()), int(np.median(counts)), int(counts.max()), int((waits == 0).sum()), int(waits.max()))
    got_missed = (sum(r["differ"] == 0 for r in missed), sum(r["differ"] > 0 and r["hit"] for r in missed))
    print(f"the {len(caught)} faults the testbench catches: one suspect, the edited line, in {got_caught[0]}; the eight registers, for the clock edge, in "
          f"{got_caught[1]}; signals that differ by the end: {got_caught[2]} to {got_caught[4]}, median {got_caught[3]}")
    print(f"  reported by the testbench at the step the first wrong wire appears: {got_caught[5]}; the longest wait: {got_caught[6]} steps")
    for w in sorted(set(waits.tolist())):
        print(f"    a wait of {w:3d} steps: {(waits == w).sum()} faults")
    print(f"the {len(missed)} it does not catch: no signal differs in {got_missed[0]}; some signal differs, and the edited line is the only suspect, in {got_missed[1]}")
    for r in rows:
        if not r["hit"] and r["differ"]:
            print("  not named:", r["number"], r["what"], r["named"], r["truth"])

    slow = next(r for r in rows if r["what"] == "0 -> 1, the constant on r_y")
    text = lab00.plant(good)[slow["number"] - 1][2]
    trace = compare(work / "fir8.v", text, work, trace="dut.p_1,dut.p_1s,dut.r_y")["trace"]
    signed = lambda values, bits: np.where(np.array(values) >= 2 ** (bits - 1), np.array(values) - 2 ** bits, np.array(values)).astype(float)
    got_slow = (slow["earliest"], slow["reported"])
    print(f"the constant on r_y, 0 -> 1: its wire p_1 first differs at step {got_slow[0]}; the testbench reports at step {got_slow[1]}")

    assert got_caught == EXPECTED_CAUGHT, got_caught
    assert got_missed == EXPECTED_MISSED, got_missed
    assert got_slow == EXPECTED_SLOW, got_slow
    order = np.argsort(counts, kind="stable")
    span = 100
    np.savez(out / "wrong_wire_runs.npz", step=np.arange(float(span)),
             p1_good=signed(trace["dut.p_1"][0], 24)[:span], p1_edited=signed(trace["dut.p_1"][1], 24)[:span],
             y_gap=(signed(trace["dut.r_y"][1], 12) - signed(trace["dut.r_y"][0], 12))[:span],
             half=np.full(2, 512.0), minus_half=np.full(2, -512.0), span=np.array([0.0, span - 1.0]),
             fault=np.arange(1.0, len(caught) + 1), differ=counts[order].astype(float),
             named=np.array([len(caught[i]["named"]) for i in order], dtype=float))
    table = ["| | Faults | One suspect, the edited line | Eight suspects, the registers | No signal differs |", "|---|---:|---:|---:|---:|",
             f"| the testbench catches | {len(caught)} | {got_caught[0]} | {got_caught[1]} | 0 |",
             f"| the testbench misses | {len(missed)} | {got_missed[1]} | 0 | {got_missed[0]} |"]
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} faults match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
