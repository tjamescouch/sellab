"""Verifying hardware, lab 00 driver: what one pass says.

sel2rtl compiles the eight-tap filter of the fixed-point course to
Verilog and writes a testbench beside it: the input samples and, for
every clock, the word the output must hold. Icarus Verilog runs the
pair and prints `RTL OK`.

The driver then asks how much that pass can tell. It plants faults in
the Verilog, one edit at a time (a constant off by one, a rounding
term dropped, a shift changed, an add turned to a subtract, a reset
value, a register that never loads, the clock edge), and runs the same
testbench on each. A fault is caught if the testbench prints `RTL FAIL`.

It does this for three testbenches: the lab's stream, the same stream
one sixteenth as loud, and the lab's stream stopped after 12 steps.
For every fault that is not caught, it asks sel2rtl's proof (yosys and
z3, the subject of lab 03) whether the edited Verilog is still the same
circuit. It runs a testbench with one added line, which also looks at
the output while reset is held. And it runs each such fault side by side
with the unedited module on 5000 random inputs.

Reads:  handouts/fir.sel, fir.json and fir_data.npz next to this script.
Writes, into the output folder:
  fir8.v, fir8_tb.v      what sel2rtl emitted for the lab's stream
  build.txt              what sel2rtl printed
  faults.txt             every fault: what was edited, and what each testbench said
  one_pass_runs.npz      for the figures
  summary.md             the results tables

The expected results below are pinned. If the tools change them, this
script fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab00_one_pass.py [output_dir]
Needs: sel2rtl importable, Icarus Verilog (iverilog, vvp), yosys, numpy.
       About 40 seconds.
"""
import json
import pathlib
import re
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).parent / "handouts"
STEPS = 301
BENCHES = ["the lab's stream", "one sixteenth as loud", "the first 12 steps"]

# Pinned, per kind of fault: how many were planted, and how many each
# testbench did NOT catch (in the order of BENCHES).
EXPECTED = {
    "a constant off by one": (17, 0, 1, 1),
    "a rounding term dropped": (9, 1, 1, 1),
    "a shift by 9, not 10": (9, 0, 0, 0),
    "a shift that does not keep the sign": (9, 9, 9, 9),
    "an add turned to a subtract": (8, 0, 0, 0),
    "the falling clock edge": (1, 0, 0, 0),
    "the output's reset value": (1, 1, 1, 1),
    "a delay register's reset value": (7, 7, 7, 7),
    "a delay register that never loads": (7, 0, 0, 0),
}
# Pinned: of the faults the lab's stream does not catch, how many the proof
# calls the same circuit, how many it does not, how many of those the
# testbench with the added reset line catches, and how many of them never
# differ at the output on 5000 random inputs.
EXPECTED_SURVIVORS = (10, 8, 1, 7)


def build(data, out):
    """Run `sel2rtl build` on the filter with this data file; what it printed."""
    r = subprocess.run([sys.executable, "-m", "sel2rtl", "build", str(HERE / "fir.sel"), "--data", str(data), "--out", str(out)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def plant(source):
    """Every single-edit fault: (kind, what was edited, the edited Verilog)."""
    lines, out = source.splitlines(), []

    def edit(i, new, kind, what):
        out.append((kind, what, "\n".join(lines[:i] + [new] + lines[i + 1:]) + "\n"))

    for i, line in enumerate(lines):
        m = re.match(r"(\s*wire signed \[23:0\] p_\d+ = 12'sd)(\d+)( \* (\w+);)", line)
        if m:
            k = int(m.group(2))
            edit(i, f"{m.group(1)}{k + 1}{m.group(3)}", "a constant off by one", f"{k} -> {k + 1}, the constant on {m.group(4)}")
            if k > 0:
                edit(i, f"{m.group(1)}{k - 1}{m.group(3)}", "a constant off by one", f"{k} -> {k - 1}, the constant on {m.group(4)}")
        if "+ 24'sd512;" in line:
            edit(i, line.replace("+ 24'sd512;", "+ 24'sd0;"), "a rounding term dropped", f"+ 512 -> + 0 in {line.split()[3]}")
        if ">>> 10;" in line:
            edit(i, line.replace(">>> 10;", ">>> 9;"), "a shift by 9, not 10", f">>> 10 -> >>> 9 in {line.split()[3]}")
            edit(i, line.replace(">>> 10;", ">> 10;"), "a shift that does not keep the sign", f">>> -> >> in {line.split()[3]}")
        m = re.match(r"(\s*wire signed \[11:0\] (q_\d+) = \w+) \+ (\w+;)", line)
        if m:
            edit(i, f"{m.group(1)} - {m.group(3)}", "an add turned to a subtract", f"+ -> - in {m.group(2)}")
        m = re.match(r"(\s*(\w+) <= )12'sd0;", line)
        if m:
            kind = "the output's reset value" if m.group(2) == "r_y" else "a delay register's reset value"
            edit(i, f"{m.group(1)}12'sd1;", kind, f"reset to 1, not 0, in {m.group(2)}")
        m = re.match(r"(\s*(d_x_\d+) <= )(\w+);", line)
        if m and m.group(3) != "12'sd0":
            edit(i, f"{m.group(1)}{m.group(2)};", "a delay register that never loads", f"{m.group(2)} keeps its value")
        if "always @(posedge clk)" in line:
            edit(i, line.replace("posedge", "negedge"), "the falling clock edge", "posedge -> negedge")
    return out


def icarus(module, bench, work):
    """Run a module with a testbench: (verdict, first step that differed or -1, the output by step)."""
    (work / "m.v").write_text(module)
    (work / "tb.v").write_text(bench)
    c = subprocess.run(["iverilog", "-o", str(work / "a.vvp"), str(work / "m.v"), str(work / "tb.v")], capture_output=True, text=True)
    assert c.returncode == 0, c.stderr
    said = subprocess.run(["vvp", str(work / "a.vvp")], capture_output=True, text=True).stdout
    first = re.search(r"MISMATCH y at step (\d+)", said)
    trace = np.array([int(v) for v in re.findall(r"STEP \d+: y=(-?\d+)", said)])
    verdict = "passes" if "RTL OK" in said else "fails"
    assert verdict == "passes" or "RTL FAIL" in said, said[-300:]
    return verdict, (int(first.group(1)) if first else -1), trace


def side_by_side(good, edited, work, clocks=5000):
    """Both modules on the same random input, compared on every falling edge, reset included: clocks that differed."""
    twin = edited.replace("module fir8(", "module fir8_edited(")
    assert twin != edited
    bench = f"""module tb;
  reg clk = 0, rst = 1;
  reg signed [11:0] x = 0;
  integer t = 0, differ = 0;
  wire signed [11:0] a, b;
  fir8 one(.clk(clk), .rst(rst), .in_x(x), .r_y(a));
  fir8_edited two(.clk(clk), .rst(rst), .in_x(x), .r_y(b));
  always #5 clk = ~clk;
  initial #12 rst = 0;
  always @(negedge clk) begin
    if (a !== b) differ = differ + 1;
    x = $random;
    t = t + 1;
    if (t == {clocks}) begin $display("DIFFER %0d", differ); $finish; end
  end
endmodule
"""
    (work / "pair.v").write_text(good + twin + bench)
    c = subprocess.run(["iverilog", "-o", str(work / "pair.vvp"), str(work / "pair.v")], capture_output=True, text=True)
    assert c.returncode == 0, c.stderr
    said = subprocess.run(["vvp", str(work / "pair.vvp")], capture_output=True, text=True).stdout
    return int(re.search(r"DIFFER (\d+)", said).group(1))


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab00_out")
    work = out / "work"
    work.mkdir(parents=True, exist_ok=True)
    data = np.load(HERE / "fir_data.npz")
    np.savez(work / "quiet.npz", x=data["x"] / 16, target=data["target"] / 16)
    said = build(HERE / "fir_data.npz", out)
    (out / "build.txt").write_text(said.replace(str(out) + "/", "out/"))
    build(work / "quiet.npz", work / "quiet")
    good = (out / "fir8.v").read_text()
    assert (work / "quiet" / "fir8.v").read_text() == good, "the quiet stream built a different module"
    assert "agree on every bit of 301 steps" in said, said
    every_step = lambda tb: tb.replace("if ((t & 63) == 0) $display", "if (1) $display")       # print the output at every step
    loud = every_step((out / "fir8_tb.v").read_text())
    quiet = every_step((work / "quiet" / "fir8_tb.v").read_text())
    assert loud.count(f"if (t == {STEPS}) begin") == 1 and loud.count("if (1) $display") == 1
    short = loud.replace(f"if (t == {STEPS}) begin", "if (t == 12) begin")
    looks_at_reset = loud.replace("  always @(negedge clk) if (!rst) begin",
                                  "  always @(negedge clk) if (rst && o_y !== 12'sd0) errors = errors + 1;\n"
                                  "  always @(negedge clk) if (!rst) begin")
    assert looks_at_reset != loud
    benches = dict(zip(BENCHES, (loud, quiet, short)))
    for name, bench in benches.items():
        assert icarus(good, bench, work)[0] == "passes", name
    assert icarus(good, looks_at_reset, work)[0] == "passes"

    faults = plant(good)
    results = {name: [icarus(text, bench, work) for _, _, text in faults] for name, bench in benches.items()}
    kinds = list(dict.fromkeys(kind for kind, _, _ in faults))
    got = {}
    for kind in kinds:
        js = [j for j, f in enumerate(faults) if f[0] == kind]
        got[kind] = (len(js),) + tuple(sum(results[name][j][0] == "passes" for j in js) for name in BENCHES)
        print(f"{kind:38s} planted {got[kind][0]:2d}   not caught: " + "   ".join(f"{name}: {n}" for name, n in zip(BENCHES, got[kind][1:])))
    total = tuple(sum(g[k] for g in got.values()) for k in range(4))
    print(f"{'all':38s} planted {total[0]:2d}   not caught: " + "   ".join(f"{name}: {n}" for name, n in zip(BENCHES, total[1:])))

    # the faults the lab's stream does not catch: is the edited Verilog still the same circuit?
    from sel2rtl import equiv, slice as sl
    report = json.loads((out / "fir8_report.json").read_text())
    sidecar = json.loads((HERE / "fir.json").read_text())
    design = sl.read_design((HERE / "fir.sel").read_text(), {**sidecar, "constants": report["solved_constants"]})
    assert equiv.prove_emitter("fir8", good, design)["status"] == "proved"
    survivors = [j for j in range(len(faults)) if results[BENCHES[0]][j][0] == "passes"]
    proof = {j: equiv.prove_emitter("fir8", faults[j][2], design)["status"] for j in survivors}
    assert set(proof.values()) <= {"proved", "FAILED"}, proof
    same = [j for j in survivors if proof[j] == "proved"]
    differ = [j for j in survivors if proof[j] == "FAILED"]
    by_reset_line = [j for j in differ if icarus(faults[j][2], looks_at_reset, work)[0] == "fails"]
    # side by side with the unedited module on 5000 random inputs: does the output ever differ?
    assert side_by_side(good, faults[0][2], work) > 0, "a caught fault did not show side by side"
    never_shows = [j for j in differ if side_by_side(good, faults[j][2], work) == 0]
    survivors_got = (len(same), len(differ), len(by_reset_line), len(never_shows))
    print(f"not caught by the lab's stream: {len(survivors)}. The proof says {len(same)} are the same circuit and {len(differ)} are not; "
          f"a testbench that also looks during reset catches {len(by_reset_line)} of those: "
          f"{[faults[j][1] for j in by_reset_line]}. Side by side with the unedited module on 5000 random inputs, "
          f"{len(never_shows)} of the {len(differ)} never differ at the output")
    extra = {name: [faults[j][1] for j in range(len(faults)) if results[name][j][0] == "passes" and j not in survivors] for name in BENCHES[1:]}
    print("caught by the lab's stream and not by:", extra)

    listing = []
    for j, (kind, what, _) in enumerate(faults):
        row = f"{j + 1:2d}  {kind}: {what}\n      " + "; ".join(
            f"{name}: " + ("NOT CAUGHT" if results[name][j][0] == "passes" else f"caught at step {results[name][j][1]}") for name in BENCHES)
        if j in proof:
            row += "\n      the proof: " + ("the same circuit" if proof[j] == "proved" else "not the same circuit")
        listing.append(row)
    (out / "faults.txt").write_text("\n".join(listing) + "\n")

    # for the figures: how many faults have been caught by each step, and one fault seen on two streams
    steps = np.arange(STEPS, dtype=float)
    runs = {"step": steps}
    for name, key in ((BENCHES[0], "loud"), (BENCHES[1], "quiet")):
        first = np.array([r[1] for r in results[name] if r[0] == "fails"])
        runs[f"caught_by_{key}"] = np.array([(first <= s).sum() for s in range(STEPS)], dtype=float)
    shown = next(j for j in range(len(faults)) if faults[j][1] in extra[BENCHES[1]])
    for name, key, bench in ((BENCHES[0], "loud", loud), (BENCHES[1], "quiet", quiet)):
        runs[f"difference_{key}"] = (results[name][shown][2] - icarus(good, bench, work)[2]).astype(float)
    runs["planted"] = np.full(2, float(len(faults)))
    runs["span"] = np.array([0.0, STEPS - 1.0])
    np.savez(out / "one_pass_runs.npz", **runs)
    print(f"the fault drawn: {faults[shown][1]}; on the lab's stream the output differs at "
          f"{int((runs['difference_loud'] != 0).sum())} of {STEPS} steps, on the quiet one at {int((runs['difference_quiet'] != 0).sum())}")

    assert got == EXPECTED, got
    assert survivors_got == EXPECTED_SURVIVORS, survivors_got
    table = ["| Kind of fault | Planted | Not caught: " + " | Not caught: ".join(BENCHES) + " |", "|---|---:|---:|---:|---:|"]
    table += [f"| {kind} | {g[0]} | {g[1]} | {g[2]} | {g[3]} |" for kind, g in got.items()]
    table += [f"| **all** | **{total[0]}** | **{total[1]}** | **{total[2]}** | **{total[3]}** |"]
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(faults)} planted faults match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
