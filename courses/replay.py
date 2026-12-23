"""Replay every lab's figures.txt through sellab's Repl.

    python courses/replay.py --write     # render handouts/<name>.png for every lab
    python courses/replay.py --check     # CI check: replay every recipe and verify outputs

Each lab directory under courses/<course>/<lab>/ may carry a `figures.txt`
with `## <name>` sections (the same format as examples/figures.txt). Every
section is fed line by line into a fresh sellab.Repl with cwd set to the lab
directory. Any command error or missing figure fails the run.
"""
from __future__ import annotations

import argparse
import os
import pathlib
import re
import sys

import matplotlib

matplotlib.use("Agg")

COURSES = pathlib.Path(__file__).resolve().parent


def parse_recipes(text: str) -> list[tuple[str, str]]:
    parts = re.split(r"(?m)^##\s+([A-Za-z0-9_.-]+)\s*\n", text)
    return [(n.strip(), body.strip()) for n, body in zip(parts[1::2], parts[2::2])]


def replay_lab(lab_dir: pathlib.Path, *, write: bool = False, check: bool = False) -> list[str]:
    import matplotlib.pyplot as plt
    import sellab

    recipes_path = lab_dir / "figures.txt"
    recipes = parse_recipes(recipes_path.read_text(encoding="utf-8"))
    if not recipes:
        raise RuntimeError(f"{recipes_path}: no ## <name> sections found")

    handouts = lab_dir / "handouts"
    handouts.mkdir(parents=True, exist_ok=True)
    rendered = []
    old_cwd = pathlib.Path.cwd()
    os.chdir(lab_dir)
    try:
        for name, body in recipes:
            r = sellab.Repl()
            said: list[str] = []
            r.say = lambda *a, _s=said: _s.append(" ".join(map(str, a)))
            for line in body.splitlines():
                stripped = line.strip()
                if not stripped or stripped.startswith("#"):
                    continue
                r.last_error = None
                said.clear()
                r.feed(line)
                r.flush()
                if r.last_error or any(
                    s.startswith(("error:", "cannot draw", "cannot compare"))
                    for s in said
                ):
                    raise RuntimeError(
                        f"{lab_dir.name}/{name}: `{line}` failed: {' '.join(said) or r.last_error}"
                    )
            if r.last_fig is None:
                raise RuntimeError(f"{lab_dir.name}/{name}: recipe produced no figure")
            out_png = handouts / f"{name}.png"
            if write:
                r.last_fig.savefig(out_png, dpi=130, facecolor=r.last_fig.get_facecolor())
            elif check and not out_png.exists():
                raise RuntimeError(
                    f"{lab_dir.name}/{name}: missing committed figure {out_png} "
                    "(run `python courses/replay.py --write`)"
                )
            plt.close(r.last_fig)
            plt.style.use("default")
            rendered.append(f"{lab_dir.relative_to(COURSES)}/{name}")
            print(f"ok {lab_dir.relative_to(COURSES)}/{name}")
    finally:
        os.chdir(old_cwd)
    return rendered


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Replay course lab figures.txt recipes.")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="render PNGs into each lab's handouts/")
    mode.add_argument("--check", action="store_true", help="replay recipes and verify committed PNGs exist")
    ap.add_argument("--only", default="", help="comma-separated lab folder names to run")
    args = ap.parse_args(argv)

    want = {w.strip() for w in args.only.split(",") if w.strip()}
    lab_files = sorted(COURSES.glob("*/*/figures.txt"))
    if not lab_files:
        print("no courses/*/*/figures.txt found", file=sys.stderr)
        return 1

    total = 0
    for f in lab_files:
        lab_dir = f.parent
        if want and lab_dir.name not in want:
            continue
        total += len(replay_lab(lab_dir, write=args.write, check=args.check))
    print(f"replayed {total} lab figure(s) OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
