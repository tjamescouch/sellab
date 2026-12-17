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

    def attempt(data, starts):
        """Build the program and solve the first converging target."""
        p = sel.Program(src, data=data) if data else sel.Program(src)
        targets = re.findall(r"^\s*([A-Za-z_]\w*)\s+via\s", src, re.M)
        targets += [t for t in re.findall(r"^\s*([A-Za-z_]\w*)\s*=\s*@", src, re.M)
                    if t not in targets]
        w, first, ft, err = None, None, None, None
        for t in targets:
            try:
                try:
                    cand = p.run(t, start=starts) if starts else p.run(t)
                except Exception:
                    if not starts:
                        raise
                    cand = p.run(t)   # starts may name another target's unknown
            except Exception as e:
                err = str(e).splitlines()[0][:120]
                continue
            if first is None:
                first, ft = cand, t
            if cand.converged:
                return cand, t, err
        return (first, ft, err) if first is not None else (None, None, err)

    # first as a bare paste; if nothing solves, the way `:use` would
    try:
        w, target, err = attempt(None, {})
    except Exception as e:
        w, target, err = None, None, str(e).splitlines()[0][:120]
    if w is None or not w.converged:
        try:
            import sellab
            raw = sellab.load_data(name)
            starts = {k.split(None, 1)[1]: raw[k]
                      for k in raw if k.startswith("start ")}
            data = {k: v for k, v in raw.items() if not k.startswith("start ")}
            w2, t2, e2 = attempt(data, starts)
            if w2 is not None and (w is None or (w2.converged and not w.converged)):
                w, target, err, row["use"] = w2, t2, e2, True
            elif w is None and e2:
                err = f"even with :use {name}: {e2}"
        except Exception:
            pass
    if w is None:
        row["status"] = "needs-driver"
        row["why"] = f"no selection solves alone: {err}"
        print(json.dumps(row))
        return
    row["target"] = target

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
