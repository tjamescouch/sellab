"""Verifying hardware, lab 03 driver: every input.

Two faults are planted in the filter of lab 00, each of which changes
the output only for particular inputs: one when the input word is 777,
one when it is 777 on two clocks running. For each the driver runs

  * the generated testbench, in Icarus Verilog and in owaveform;
  * a side-by-side run with the unedited module on a million random
    inputs, noting every clock at which the outputs differ;
  * sel2rtl's equivalence proof (yosys reads the Verilog, z3 compares
    it with the compiler's description for every state and input).

It then puts all 68 faults of lab 00 through the proof, and asks the
second proof, that no value leaves the word, for five different
promises about the input. Last, it runs the filter on a stream that
goes to 1.7 for twelve samples, inside one of those promises.

Reads:  handouts/ next to this script (fir.sel, fir.json, fir_data.npz),
        lab 00's driver (its fault list and helpers) and lab 01's
        run_owaveform.mjs.
Writes, into the output folder:
  build_prove.txt     what `sel2rtl build --prove` printed
  proofs.txt          what each proof and each refusal said
  proof_runs.npz      for the figures
  summary.md          the results tables

The expected results below are pinned. If the tools change them, this
script fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab03_proof.py [output_dir]
Needs: sel2rtl importable, Icarus Verilog, yosys, Node and owaveform's
       packages (see lab 01), numpy. About a minute.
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

OWAVEFORM = LAB.parent / "lab01-two-simulators" / "run_owaveform.mjs"
CLOCKS = 1_000_000
OUTPUT_LINE = "wire signed [11:0] n_y = q_17;"
RARE = {"one input word": "wire signed [11:0] n_y = (in_x == 12'sd777) ? q_17 + 12'sd1 : q_17;",
        "the same word twice running": "wire signed [11:0] n_y = (in_x == 12'sd777 && d_x_1 == 12'sd777) ? q_17 + 12'sd1 : q_17;"}
PROMISES = [1.0, 1.5, 1.7, 2.0, None]

# Pinned, per rare fault: the testbench's verdict in Icarus Verilog and in
# owaveform; clocks that differed in the first 5000 and in a million random
# ones; the first such clock (-1 for none); and the proof's answer.
EXPECTED = {
    "one input word": ("passes", "passes", 1, 228, 3613, "FAILED"),
    "the same word twice running": ("passes", "passes", 0, 0, -1, "FAILED"),
}
# Pinned: the 68 faults of lab 00 as (caught by the testbench and rejected by
# the proof, caught and proved the same, missed and rejected, missed and proved).
EXPECTED_SIXTY_EIGHT = (50, 0, 8, 10)
# Pinned: what the no-overflow proof answers for each promise about the input.
EXPECTED_OVERFLOW = {
    "x within 1": "proved",
    "x within 1.5": "proved",
    "x within 1.7": "unprovable",
    "x within 2": "refused",
    "no promise": "not checked",
}
# Pinned: on the stream that goes to 1.7, the float answer's peak and the
# hardware's lowest value (three places), and whether the build is refused.
EXPECTED_HOT = ("2.023", "-1.976", True)


def side_by_side(good, edited, work, clocks):
    """Both modules on the same random inputs: the clocks at which the outputs differ."""
    twin = edited.replace("module fir8(", "module fir8_edited(")
    bench = f"""module tb;
  reg clk = 0, rst = 1;
  reg signed [11:0] x = 0;
  integer t = 0;
  wire signed [11:0] a, b;
  fir8 one(.clk(clk), .rst(rst), .in_x(x), .r_y(a));
  fir8_edited two(.clk(clk), .rst(rst), .in_x(x), .r_y(b));
  always #5 clk = ~clk;
  initial #12 rst = 0;
  always @(negedge clk) begin
    if (a !== b) $display("DIFFER %0d", t);
    x = $random;
    t = t + 1;
    if (t == {clocks}) $finish;
  end
endmodule
"""
    (work / "pair.v").write_text(good + twin + bench)
    c = subprocess.run(["iverilog", "-o", str(work / "pair.vvp"), str(work / "pair.v")], capture_output=True, text=True)
    assert c.returncode == 0, c.stderr
    said = subprocess.run(["vvp", str(work / "pair.vvp")], capture_output=True, text=True).stdout
    return np.array([int(v) for v in re.findall(r"DIFFER (\d+)", said)])


def in_owaveform(module, bench, work):
    (work / "m.v").write_text(module)
    (work / "tb.v").write_text(bench)
    r = subprocess.run(["node", str(OWAVEFORM), str(work / "m.v"), str(work / "tb.v")], capture_output=True, text=True)
    assert r.returncode == 0, "owaveform did not run (see lab 01's setup):\n" + r.stderr[-400:]
    return "passes" if "RTL OK" in r.stdout else "fails"


def run_on(module, words, work):
    """The module's output word after each clock, for these input words."""
    table = "\n".join(f"    m[{i}] = {'-' if w < 0 else ''}12'sd{abs(int(w))};" for i, w in enumerate(words))
    bench = f"""module tb;
  reg clk = 0, rst = 1;
  integer t = 0;
  reg signed [11:0] m [0:{len(words) - 1}];
  wire signed [11:0] y;
  fir8 dut(.clk(clk), .rst(rst), .in_x(m[t]), .r_y(y));
  always #5 clk = ~clk;
  initial begin
{table}
    #12 rst = 0;
  end
  always @(negedge clk) if (!rst) begin
    $display("Y %0d", y);
    t = t + 1;
    if (t == {len(words)}) $finish;
  end
endmodule
"""
    (work / "hot.v").write_text(module + bench)
    c = subprocess.run(["iverilog", "-o", str(work / "hot.vvp"), str(work / "hot.v")], capture_output=True, text=True)
    assert c.returncode == 0, c.stderr
    said = subprocess.run(["vvp", str(work / "hot.vvp")], capture_output=True, text=True).stdout
    return np.array([int(v) for v in re.findall(r"Y (-?\d+)", said)], dtype=float)


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab03_out")
    work = out / "work"
    work.mkdir(parents=True, exist_ok=True)
    from sel2rtl import equiv, slice as sl
    sidecar = json.loads((HERE / "fir.json").read_text())
    log = []

    r = subprocess.run([sys.executable, "-m", "sel2rtl", "build", str(HERE / "fir.sel"), "--prove", "--out", str(work / "b")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    (out / "build_prove.txt").write_text(r.stdout.replace(str(work / "b") + "/", "out/"))
    good = (work / "b" / "fir8.v").read_text()
    bench = (work / "b" / "fir8_tb.v").read_text()
    report = json.loads((work / "b" / "fir8_report.json").read_text())
    assert report["checks"] == {"simulation": "passed", "overflow": "proved", "equivalence": "proved"}, report["checks"]
    design = sl.read_design((HERE / "fir.sel").read_text(), {**sidecar, "constants": report["solved_constants"]})
    prove = lambda text: equiv.prove_emitter("fir8", text, design)

    # two faults that need particular inputs
    assert good.count(OUTPUT_LINE) == 1
    words = set(int(sign + digits) for sign, digits in re.findall(r"m_x\[\d+\] = (-?)12'sd(\d+);", bench))
    assert 777 not in words, "the lab's stream contains the word 777"
    got, runs = {}, {}
    for label, line in RARE.items():
        edited = good.replace(OUTPUT_LINE, line)
        differ = side_by_side(good, edited, work, CLOCKS)
        answer = prove(edited)
        got[label] = (lab00.icarus(edited, bench, work)[0], in_owaveform(edited, bench, work), int((differ < 5000).sum()), len(differ),
                      int(differ[0]) if len(differ) else -1, answer["status"])
        log.append(f"== the proof on the fault '{label}'\n{answer['status']}: {answer.get('verdict', '')}")
        runs[label] = differ
        print(f"{label}: the testbench {got[label][0]} in Icarus Verilog and {got[label][1]} in owaveform; side by side, the outputs differ at "
              f"{got[label][2]} of the first 5000 random clocks and {got[label][3]} of {CLOCKS:,}"
              + (f" (first at clock {got[label][4]})" if len(differ) else "") + f"; the proof: {answer['status']}")

    # lab 00's 68 faults: the testbench against the proof
    faults = lab00.plant(good)
    cells = {(c, p): 0 for c in ("fails", "passes") for p in ("FAILED", "proved")}
    for _, _, text in faults:
        cells[(lab00.icarus(text, bench, work)[0], prove(text)["status"])] += 1
    sixty_eight = (cells[("fails", "FAILED")], cells[("fails", "proved")], cells[("passes", "FAILED")], cells[("passes", "proved")])
    print(f"lab 00's 68 faults: caught by the testbench and rejected by the proof {sixty_eight[0]}; caught and proved the same {sixty_eight[1]}; "
          f"missed and rejected {sixty_eight[2]}; missed and proved the same {sixty_eight[3]}")

    # the second proof: no value leaves the word, for each promise about the input
    overflow = {}
    for promise in PROMISES:
        side = dict(sidecar)
        if promise is None:
            side.pop("formal")
        else:
            side["formal"] = {"bounds": {"x": [-promise, promise]}}
        (work / "side.json").write_text(json.dumps(side))
        r = subprocess.run([sys.executable, "-m", "sel2rtl", "build", str(HERE / "fir.sel"), "--sidecar", str(work / "side.json"),
                            "--data", str(HERE / "fir_data.npz"), "--prove", "--out", str(work / "p")], capture_output=True, text=True)
        said = next(ln.strip() for ln in r.stdout.splitlines() if ln.strip().startswith("no overflow"))
        key = "no promise" if promise is None else f"x within {promise:g}"
        overflow[key] = json.loads((work / "p" / "fir8_report.json").read_text())["checks"]["overflow"]
        log.append(f"== no overflow, {key}\n{said}")
        print(f"{key:16s} {overflow[key]:12s} {said[:110]}")

    # a stream inside the 1.7 promise that goes to 1.7 for twelve samples
    data = np.load(HERE / "fir_data.npz")
    taps = np.array(report["solved_constants"]["h"], float)
    x = data["x"].copy()
    x[100:112] = 1.7
    exact = np.array([sum(taps[i] * x[t - 1 - i] for i in range(8) if t - 1 - i >= 0) for t in range(1, len(x) + 1)])
    np.savez(work / "hot.npz", x=x, target=np.concatenate([[0.0], exact[:-1]]))
    side = dict(sidecar)
    side["formal"] = {"bounds": {"x": [-1.7, 1.7]}}
    (work / "side.json").write_text(json.dumps(side))
    r = subprocess.run([sys.executable, "-m", "sel2rtl", "build", str(HERE / "fir.sel"), "--sidecar", str(work / "side.json"),
                        "--data", str(work / "hot.npz"), "--out", str(work / "h")], capture_output=True, text=True)
    refused = "REFUSED" in r.stdout
    log.append(f"== sel2rtl build on the stream that goes to 1.7\n{r.stdout.strip()}")
    hardware = run_on(good, np.round(x * 1024), work) / 1024
    hot = (f"{exact.max():.3f}", f"{hardware.min():.3f}", refused)
    print(f"on a stream that goes to 1.7: the float answer peaks at {hot[0]}, the hardware's output goes to {hot[1]}; the build is "
          + ("refused" if refused else "accepted") + f": {r.stdout.strip()[:140]}")
    (out / "proofs.txt").write_text("\n\n".join(log) + "\n")

    assert got == EXPECTED, got
    assert sixty_eight == EXPECTED_SIXTY_EIGHT, sixty_eight
    assert overflow == EXPECTED_OVERFLOW, overflow
    assert hot == EXPECTED_HOT, hot
    one = runs["one input word"]
    tried = np.unique(np.round(np.logspace(2, 6, 200)))
    np.savez(out / "proof_runs.npz", tried=tried, found_one=np.array([(one < n).sum() for n in tried], dtype=float),
             found_two=np.array([(runs["the same word twice running"] < n).sum() for n in tried], dtype=float),
             step=np.arange(80.0, 140.0), exact=exact[80:140], hardware=hardware[80:140],
             top=np.full(2, 2047 / 1024), bottom=np.full(2, -2.0), span=np.array([80.0, 139.0]))
    table = ["| Fault | Generated testbench, Icarus Verilog | owaveform | Clocks that differ in 5000 random | In 1,000,000 | The proof |", "|---|---|---|---:|---:|---|"]
    table += [f"| {label} | {g[0]} | {g[1]} | {g[2]} | {g[3]} | {g[5]} |" for label, g in got.items()]
    table += ["", "| Promise about the input | No overflow |", "|---|---|"] + [f"| {k} | {v} |" for k, v in overflow.items()]
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"both rare faults, the 68 of lab 00 and {len(PROMISES)} promises match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
