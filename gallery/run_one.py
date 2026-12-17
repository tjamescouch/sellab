"""Draw ONE sel example's default picture, exactly as sellab would.

    python gallery/run_one.py <example_dir> <out.png>

Loads the example's .sel program verbatim (no driver, no data files
beyond what the program itself reads), solves the first strategy line
that solves, and hands the witness to selplot's DEFAULT chooser -- the
same path a `:plot`-less sellab session takes. Prints one JSON row on
stdout; the gallery builder collects them.

Failing honestly is part of the measurement: an example whose .sel
cannot run without its run.py driver scores "needs-driver", and that
row tells us how far "just paste the program" gets.
"""
import json
import pathlib
import re
import sys

import matplotlib

matplotlib.use("Agg")


def main():
    ex = pathlib.Path(sys.argv[1]).resolve()
    out = pathlib.Path(sys.argv[2]).resolve()
    name = ex.name
    row = {"name": name, "status": "error", "target": None,
           "kind": None, "evidence": None, "why": None}

    sel_files = sorted(ex.glob("*.sel"))
    main_sel = ex / f"{name}.sel"
    if main_sel.exists():
        sel_files = [main_sel] + [f for f in sel_files if f != main_sel]
    if not sel_files:
        row["status"] = "no-sel-file"
        print(json.dumps(row))
        return

    import os

    os.chdir(ex)                 # programs read their data relative to home
    import sel
    import selplot
    from selplot._inspect import inspect

    src = sel_files[0].read_text()
    row["file"] = sel_files[0].name
    try:
        p = sel.Program(src)
    except Exception as e:
        row["status"] = "needs-driver"
        row["why"] = f"does not load alone: {str(e).splitlines()[0][:120]}"
        print(json.dumps(row))
        return

    # the targets, in the program's own order: strategy lines first
    targets = re.findall(r"^\s*([A-Za-z_]\w*)\s+via\s", src, re.M)
    targets += [t for t in re.findall(r"^\s*([A-Za-z_]\w*)\s*=\s*@", src, re.M)
                if t not in targets]
    # prefer the first CONVERGED solve, as a person pasting the file
    # would; keep the first honest failure picture when none converge
    w, first, err = None, None, None
    for t in targets:
        try:
            cand = p.run(t)
        except Exception as e:
            err = str(e).splitlines()[0][:120]
            continue
        if first is None:
            first, row["target"] = cand, t
        if cand.converged:
            w, row["target"] = cand, t
            break
    w = w or first
    if w is None:
        row["status"] = "needs-driver"
        row["why"] = f"no selection solves alone: {err}"
        print(json.dumps(row))
        return

    try:
        d = inspect(w)
        fig = selplot.plot(w, show=False)
        fig.savefig(out, dpi=110)
        row["status"] = "ok"
        row["kind"] = d.subject.plot_kind
        row["evidence"] = d.evidence.line()
        row["why"] = d.why
    except Exception as e:
        row["status"] = "no-picture"
        row["why"] = str(e).splitlines()[0][:120]
    print(json.dumps(row))


if __name__ == "__main__":
    main()
