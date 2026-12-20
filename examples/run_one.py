"""Draw ONE sel example's row, exactly as a person pasting it would.

    python examples/run_one.py <example_dir> <out.png>

The whole row is a replayed REPL session: the example's .sel is fed to
sellab's Repl line by line (the paste path, buffering and all), each
target is referenced until one certifies, and the row's image is what
that session leaves on screen -- the default picture, or the
program's own `picture` definition. A program that cannot
run bare is replayed again behind `:use <name>`. Failing honestly is
part of the measurement: a row that fails HERE fails for a student
pasting it too, which is exactly what the row must say.
"""
import json
import pathlib
import re
import sys

import matplotlib

matplotlib.use("Agg")


def targets_of(src: str) -> list[str]:
    ts = re.findall(r"^\s*([A-Za-z_]\w*)\s+via\s", src, re.M)
    ts += [t for t in re.findall(r"^\s*([A-Za-z_]\w*)\s*=\s*@", src, re.M)
           if t not in ts]
    return ts


def replay(name: str, src: str, use: bool):
    """One REPL session: (witness, target, fig, err, pictured, repl) of
    the first certifying target (or the first that ran at all)."""
    import sellab
    r = sellab.Repl()
    r.say = lambda *a, **k: print(*a, file=sys.stderr)
    if use:
        r.feed(f":use {name}")
    for ln in src.splitlines():
        r.feed(ln)
    r.flush()
    pictured = ("picture" in r.s.names()
                and "picture" not in r.s.selections())
    w = target = err = None
    for t in targets_of(src):
        r.last_witness = None
        r.feed(t)
        r.flush()
        cand = r.last_witness
        if cand is None:
            err = ((r.last_error or "").splitlines() or [""])[0][:120] or err
            continue
        if w is None:
            w, target = cand, t
        if cand.converged:
            w, target = cand, t
            break
    if target is not None:
        # re-reference the kept target: its picture may have been
        # painted over by a later target's try
        r.feed(target)
        r.flush()
        w = r.last_witness or w
    elif pictured:
        # no target is a selection (grpo's iterate ladder): the
        # program's own picture definition still evaluates and draws
        r.feed(":plot picture")
    return w, target, r.last_fig, err, pictured, r


def render_artifacts(repl, out_dir, cap=8):
    """The session's artifact walk, rendered to files: what :step would
    show, one image per tensor (scalars keep their printed line). The
    first few only -- a page, not an archive."""
    if repl is None:
        return []
    from sellab._image import image
    for old in out_dir.glob("artifact-*.png"):   # a rebuild starts clean
        old.unlink()
    entries = []
    # the solve's own tensors first: they are the page's point, and the
    # cap must not spend itself on a dataset's input matrices
    items = sorted(repl.s.artifacts.items(),
                   key=lambda kv: 0 if kv[1].origin.startswith("solve") else 1)
    for i, (key, art) in enumerate(items):
        if i >= cap:
            entries.append({"key": f"... {len(repl.s.artifacts) - cap} more",
                            "png": None, "text": "artifact walk truncated"})
            break
        try:
            fig, text = image(art)
        except Exception as ex:
            entries.append({"key": key, "png": None,
                            "text": f"cannot image: {str(ex).splitlines()[0][:100]}"})
            continue
        e = {"key": key, "png": None, "text": text}
        if fig is not None:
            safe = re.sub(r"[^A-Za-z0-9_.-]", "_", key)
            fname = f"artifact-{i}-{safe}.png"
            try:
                fig.savefig(out_dir / fname, dpi=110)
                e["png"] = fname
            except Exception:
                pass
            import matplotlib.pyplot as plt
            plt.close(fig)
        entries.append(e)
    return entries


def figures(text):
    """figures.txt as {example: its lines}."""
    parts = re.split(r"(?m)^## (\w+)\n", text)
    return {n: body.strip() for n, body in zip(parts[1::2], parts[2::2])}


def render_views(repl, name, out_dir):
    """The example's further views (views.json): each a command typed into
    the same session, kept with the words the session answered. A view may
    set up its look on earlier lines (:dark); the next one starts light."""
    import matplotlib.pyplot as plt
    here = pathlib.Path(__file__).resolve().parent
    for old in out_dir.glob("view-*.png"):
        old.unlink()
    out = []
    cmds = json.loads((here / "views.json").read_text()).get(name, [])
    figure = figures((here / "figures.txt").read_text()).get(name)
    for i, cmd in enumerate(([figure] if figure else []) + cmds):
        said, before = [], repl.last_fig
        repl.say = lambda *a: said.append(" ".join(map(str, a)))
        for line in cmd.splitlines():
            said.clear()
            repl.last_error = None
            repl.feed(line)
            repl.flush()
            if repl.last_error or any(s.startswith("cannot draw") for s in said):
                print(f"{name}: {line}: {' '.join(said)}", file=sys.stderr)
                if cmd is figure:      # half a figure is not the figure
                    repl.last_fig = before
                    break
        e = {"cmd": cmd, "png": None, "text": " ".join(said)}
        if cmd is figure:
            e["figure"] = True
        if repl.last_fig is not before:
            e["png"] = f"view-{i}.png"
            repl.last_fig.savefig(out_dir / e["png"], dpi=110)
        plt.style.use("default")
        out.append(e)
    return out


def export_data(repl, out_dir):
    """The same walk as tensors, for the interactive viewer; a row that
    cannot export says so without failing the render."""
    if repl is None:
        return False
    try:
        from sellab._export import export_walk
        export_walk(repl, out_dir / "data")
        return True
    except Exception as ex:
        print(f"data export failed: {str(ex).splitlines()[0][:100]}",
              file=sys.stderr)
        return False


def main():
    ex = pathlib.Path(sys.argv[1]).resolve()
    out = pathlib.Path(sys.argv[2]).resolve()
    name = ex.name
    here = pathlib.Path(__file__).resolve().parent
    row = {"name": name, "status": "error", "target": None,
           "kind": None, "evidence": None, "why": None}

    sel_files = sorted(ex.glob("*.sel"))
    main_sel = ex / f"{name}.sel"
    if main_sel.exists():
        sel_files = [main_sel] + [f for f in sel_files if f != main_sel]
    if name == "dicom":          # the ct example's program, on a real slice
        sel_files = [ex.parent / "ct" / "ct.sel"]
    if not sel_files:
        row["status"] = "no-sel-file"
        print(json.dumps(row))
        return

    import os

    os.chdir(ex)                 # programs read their data relative to home
    src = sel_files[0].read_text()
    row["file"] = os.path.relpath(sel_files[0], ex)
    # first as a bare paste; if nothing certifies, again behind :use
    repl = None
    try:
        w, target, fig, err, pictured, repl = replay(name, src, False)
    except Exception as e:
        w, target, fig, err, pictured = None, None, None, str(e).splitlines()[0][:120], False
    if w is None or not w.converged:
        import sellab
        if name in sellab.loader_names():
            try:
                w2, t2, fig2, e2, p2, repl2 = replay(name, src, True)
            except Exception as e:
                w2, t2, fig2, e2, p2, repl2 = None, None, None, str(e).splitlines()[0][:120], False, None
            if w2 is not None and (w is None or (w2.converged and not w.converged)):
                w, target, fig, err, pictured, row["use"] = w2, t2, fig2, e2, p2, True
                repl = repl2
            elif w is None and fig is None and fig2 is not None:
                # no witness either way, but the :use session's program
                # still drew its own picture (grpo's evaluated ladder)
                fig, pictured, row["use"] = fig2, p2, True
                repl = repl2
            elif w is None and e2:
                err = f"even with :use {name}: {e2}"
    if w is None and fig is not None and pictured:
        # no selection certified, but the program's picture evaluated
        # (a fixed-budget iterate ladder has no verdict to give)
        fig.savefig(out, dpi=110)
        row.update(status="ok", kind="picture",
                   evidence="evaluated; nothing here is solved to a "
                            "convergence verdict",
                   why="the program defines its own picture")
        row["views"] = render_views(repl, name, out.parent)
        row["data"] = export_data(repl, out.parent)
        print(json.dumps(row))
        return
    if w is None:
        if err and any(k in err.lower() for k in (
            "could not download", "incompleteread", "urlerror",
            "connection reset", "timed out", "http error",
        )):
            row["status"] = "fetch-error"
            row["why"] = f"data fetch failed: {err}"
        else:
            row["status"] = "needs-driver"
            row["why"] = f"no selection solves alone: {err}"
        print(json.dumps(row))
        return
    row["target"] = target

    from selplot._inspect import inspect

    try:
        d = inspect(w)
        if fig is None:
            raise ValueError("the session drew nothing")
        fig.savefig(out, dpi=110)
        row["status"] = "ok"
        row["evidence"] = d.evidence.line()
        if pictured:
            row["kind"] = "picture"
            row["why"] = "the program defines its own picture"
        else:
            row["kind"] = d.subject.plot_kind
            row["why"] = d.why
        row["views"] = render_views(repl, name, out.parent)
        row["artifacts"] = render_artifacts(repl, out.parent)
        row["data"] = export_data(repl, out.parent)
    except Exception as e:
        row["status"] = "no-picture"
        row["why"] = str(e).splitlines()[0][:120]
    print(json.dumps(row))


if __name__ == "__main__":
    main()
