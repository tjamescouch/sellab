"""The sellab examples page: sel's example gallery, drawn by the DEFAULTS.

    SEL_REPO=/path/to/sel python examples/make_gallery.py           # build all
    SEL_REPO=... python examples/make_gallery.py --only lqr,pll    # a subset
    SEL_REPO=... python examples/make_gallery.py --check lqr,pll   # CI replay

For every example on sel's front page, in the same order, run the bare
.sel program and keep whatever picture sellab's defaults choose -- next
to a link to the example's handcrafted figure. The gap between the two
columns is the score: the closer the defaults come to the picture a
person crafted, the better the defaults are doing. Examples that cannot
run without their run.py driver say so in their row; that distance is
measured too, not hidden.

Writes examples/files/<name>/ (default.png, the artifact walk's renders,
and the example's own README.md), examples/manifest.json and
examples/README.md, mirroring sel's examples/README.md sections and
order exactly. The top page shows one picture from each side of every
example; the rest live on each example's own page.
--check re-runs the named examples into a scratch dir and asserts their
status, chosen target and picture kind match the committed manifest.
"""
import argparse
import concurrent.futures as cf
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
TIMEOUT = 900                       # per example; slow solves fail honestly
RAW = "https://raw.githubusercontent.com/tjamescouch/sel/main/examples"
# blob links land on the rendered README, not a directory listing that
# pushes it below the fold
REPO = "https://github.com/tjamescouch/sel/blob/main/examples"


def sel_repo() -> pathlib.Path:
    p = os.environ.get("SEL_REPO")
    if not p:
        sys.exit("set SEL_REPO to a sel checkout (its examples/ is the mirror)")
    p = pathlib.Path(p).resolve()
    if not (p / "examples" / "README.md").exists():
        sys.exit(f"{p} has no examples/README.md")
    return p


def gallery_order(repo: pathlib.Path) -> list[str]:
    return [n for _, n in sectioned_order(repo)]


def story_for(repo: pathlib.Path) -> dict:
    """Each example's front-page story, parsed from sel's README: the
    one-line description and the Check sentence -- the information the
    raw tensors do not carry."""
    txt = (repo / "examples" / "README.md").read_text()
    out = {}
    for section, name in sectioned_order(repo):
        m = re.search(r'<b><a href="files/' + name + r'/(?:README\.md)?">' + name
                      + r"</a></b> — (.*?)</p>", txt, re.S)
        if not m:
            out[name] = {"section": section}
            continue
        body = m.group(1).strip()
        desc, _, check = body.partition("<br>Check: ")
        clean = lambda t: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t)).strip()
        out[name] = {"section": section, "description": clean(desc),
                     "check": clean(check)}
    return out


def enrich(rows: list[dict], repo: pathlib.Path) -> list[dict]:
    story = story_for(repo)
    for r in rows:
        r.update(story.get(r["name"], {}))
        r["crafted"] = crafted_png(repo, r["name"])
        r["face"] = face_png(r)
    return rows


def face_png(r: dict) -> str | None:
    """sellab's picture for the top page: the one figures.txt composes, else
    the default, unless that is a bare number, nothing, or one cut through a
    volume. Then the first closer look stands in, if the example has one."""
    if r["status"] != "ok":
        return None
    for v in r.get("views") or []:
        if v.get("figure") and v.get("png"):
            return v["png"]
    views = [v["png"] for v in r.get("views") or [] if v.get("png")]
    if r.get("kind") in ("text", "none", "slice") and views:
        return views[0]
    return "default.png"


def side_by_side(r: dict) -> list[str]:
    """The example in sel and in sellab, next to each other."""
    name = r["name"]
    left = (f'<a href="{REPO}/files/{name}/README.md"><img src="{RAW}/files/{name}/{r["crafted"]}" '
            f'width="440" alt="{name}, drawn by its sel example"></a>'
            if r.get("crafted") else "*(no handcrafted figure)*")
    if not r.get("face"):
        return ["| sel, by hand |", "|---|", f"| {left} |", ""]
    said, lines = "by default", []
    if r["face"] != "default.png":
        cmd = next(v["cmd"] for v in r["views"] if v.get("png") == r["face"])
        n = len(cmd.splitlines())
        said = f"`{cmd}`".replace("|", "\\|") if n == 1 else f"{n} more lines"
        if n > 1:
            lines = ["<details><summary>the lines that drew sellab's picture"
                     " (type them after the program)</summary>", "",
                     "```sel", cmd, "```", "", "</details>", ""]
    right = (f'<a href="files/{name}/README.md"><img src="files/{name}/{r["face"]}" '
             f'width="440" alt="{name}, drawn by sellab"></a>')
    return [f"| sel, by hand | sellab, {said} |", "|---|---|", f"| {left} | {right} |", ""] + lines


def sectioned_order(repo: pathlib.Path) -> list[tuple[str, str]]:
    """(section, name) pairs in sel's own front-page order."""
    txt = (repo / "examples" / "README.md").read_text()
    out, section = [], ""
    for m in re.finditer(r'^## (.+)$|<b><a href="files/([a-z0-9]+)/(?:README\.md)?">', txt, re.M):
        if m.group(1):
            section = m.group(1).strip()
        elif m.group(2):
            out.append((section, m.group(2)))
    return out


def crafted_png(repo: pathlib.Path, name: str) -> str | None:
    d = repo / "examples" / "files" / name
    best = d / f"{name}.png"
    if best.exists():
        return best.name
    pngs = sorted(d.glob("*.png"))
    return pngs[0].name if pngs else None


def run_one(repo: pathlib.Path, name: str, out_dir: pathlib.Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "default.png"
    try:
        r = subprocess.run(
            [sys.executable, str(HERE / "run_one.py"),
             str(repo / "examples" / "files" / name), str(out)],
            capture_output=True, text=True, timeout=TIMEOUT)
        line = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
        row = json.loads(line) if line.startswith("{") else {
            "name": name, "status": "error",
            "why": (r.stderr.strip().splitlines() or ["no output"])[-1][:120]}
    except subprocess.TimeoutExpired:
        row = {"name": name, "status": "timeout",
               "why": f"no answer in {TIMEOUT}s -- a staged or long solve"}
    row["name"] = name
    return row


def math_for(repo: pathlib.Path, name: str, fname: str | None) -> str:
    """Hand-written TeX for an example's objective, inline in its .sel as
    a `-- math:` comment. It restates what the program itself says -- a
    caption in notation, never a claim beyond the code."""
    p = repo / "examples" / "files" / name / (fname or f"{name}.sel")
    if not p.exists():
        return ""
    for line in p.read_text().splitlines():
        if line.lstrip().startswith("-- math:"):
            return line.split("-- math:", 1)[1].strip()
    return ""


def sel_source(repo: pathlib.Path, name: str, fname: str | None) -> str:
    if not fname:
        return ""
    f = repo / "examples" / "files" / name / fname
    try:
        return f.read_text().rstrip()
    except OSError:
        return ""


def build_md(rows: list[dict], repo: pathlib.Path) -> str:
    ok = sum(1 for r in rows if r["status"] == "ok")
    pic = sum(1 for r in rows if r["status"] == "ok" and r.get("kind") == "picture")
    by = {r["name"]: r for r in rows}
    out = [
        "# sel's examples, drawn in sellab",
        "",
        "sel's [example gallery](" + REPO + "/README.md), replayed in sellab "
        "with **no Python driver**: each bare `.sel` program is solved in a "
        "session and drawn there. Next to it, the figure the example's "
        "author crafted by hand. The sections and order mirror sel's own "
        "examples page exactly.",
        "",
        "**The gap between the columns is the score.** An example that "
        "cannot run without its driver says so in its row, and that "
        "distance is measured too, not hidden.",
        "",
        "**Every row carries the program.** Open *the program* under an "
        "example and paste it straight into a `sellab` session -- the "
        "fences are paste-ready, no prompts to strip; a leading `:use` line "
        "binds the example's data through sellab's dataloader registry. "
        "Where the row draws, "
        "that paste is all it took.",
        "",
        "**The picture shown here is usually not the default one.** It is "
        "drawn by a few more lines typed into the same session, and they are "
        "under each picture. They use only sel and sellab: `:panel`, `:add` "
        "and `:figure`. The default picture, which takes no lines at all, is "
        "on the example's own page.",
        "",
        "**More pictures live behind the click.** Each example's page "
        "(`files/<name>/`) holds the default picture, any closer looks, "
        "and the session's **artifact walk**: every "
        "tensor the solve produced, rendered the way `:step` shows it -- "
        "solved functions on their own domains, matrices as heatmaps, "
        "volumes as a multiplanar reformat.",
        "",
        "**And the tensors themselves ship alongside the pixels -- "
        "[the gallery is live](https://tjamescouch.github.io/sellab/examples/viewer/).** Each "
        "page's `data/` holds the walk as binaries plus an `index.json`, "
        "and [`viewer/`](https://tjamescouch.github.io/sellab/examples/viewer/) is a dependency-free page "
        "that draws them in the browser: re-window an image, scrub a "
        "volume's cuts, read a curve off its real axis. Every example "
        "opens on its own `picture` definition, the checked quantity, "
        "never a flattering slice. (Locally: `python -m http.server` in "
        "`examples/`, then `localhost:8000/viewer/`.)",
        "",
        f"{ok} of {len(rows)} examples draw a default picture today -- "
        f"and the honest number inside that: **{pic} of the {ok} draw "
        "the program's own `picture` definition**, the quantity the "
        f"example's author plotted; the other {ok - pic} draw the "
        "selection's first unknown, which can be an ansatz helper "
        "rather than the answer. Closing that gap is the current work: "
        "a `picture` definition in the .sel is the mechanism. "
        "Generated against the sel checkout named in "
        "`examples/manifest.json`; CI replays the quick subset and holds "
        "each row's status, target and picture kind to this file.",
        "",
    ]
    section = None
    for sec, name in sectioned_order(repo):
        r = by.get(name)
        if r is None:
            continue
        if sec != section:
            section = sec
            out.append(f"## {sec}")
            out.append("")
        out.append(f"### [{name}](files/{name}/README.md)")
        out.append("")
        if r["status"] == "ok":
            ev = (r.get("evidence") or "").replace("|", "\\|")
            n_art = len([a for a in (r.get("artifacts") or []) if a.get("png")])
            walk = f", {n_art} artifact renders" if n_art else ""
            if r.get("kind") == "picture" and not r.get("target"):
                head = ("no selection to certify: the program's own "
                        "`picture` definition, evaluated")
            elif r.get("kind") == "picture":
                head = (f"solved `{r.get('target')}`; the program's own "
                        "`picture` definition drew it")
            else:
                head = f"default chose `{r.get('target')}` as a {r.get('kind')}"
            out.append(f"*{head}* — [the pictures](files/{name}/README.md) "
                       f"(default{walk}, and the handcrafted figure)  ")
            out.append(f"*{ev}*")
        else:
            out.append(f"**{r['status']}** -- {r.get('why') or ''} "
                       f"([the row](files/{name}/README.md))")
        out.append("")
        out += side_by_side(r)
        tex = math_for(repo, name, r.get("file"))
        if tex:
            out.append("```math\n" + tex + "\n```")
            out.append("")
        src_txt = sel_source(repo, name, r.get("file"))
        if src_txt:
            used = r.get("use")
            summary = (" (paste it into sellab -- the :use line fetches its data)"
                       if used else
                       " (paste it into sellab)" if r["status"] == "ok"
                       else " (needs its driver's data today)")
            out.append("<details><summary>the program" + summary + "</summary>")
            out.append("")
            out.append("```sel")
            if used:
                out.append(f":use {name}")
            out.append(src_txt)
            out.append("```")
            out.append("")
            out.append("</details>")
            out.append("")
    return "\n".join(out) + "\n"


def build_example_md(r: dict, repo: pathlib.Path) -> str:
    """One example's page: default vs handcrafted, the evidence, the
    program, and the artifact walk's renders."""
    name = r["name"]
    crafted = crafted_png(repo, name)
    right = (f'<img src="{RAW}/files/{name}/{crafted}" width="440">'
             if crafted else "*(no handcrafted figure)*")
    out = [f"# {name}", "",
           f"[&larr; the gallery](../../README.md) &middot; "
           f"[the sel example]({REPO}/files/{name}/README.md)", ""]
    if r["status"] == "ok":
        out.append("| sellab default | handcrafted |")
        out.append("|---|---|")
        out.append(f'| <img src="default.png" width="440"> | {right} |')
        out.append("")
        if r.get("kind") == "picture" and not r.get("target"):
            out.append("*no selection to certify: the program's own "
                       "`picture` definition, evaluated*  ")
        elif r.get("kind") == "picture":
            out.append(f"*solved `{r.get('target')}`; the program's own "
                       "`picture` definition drew it*  ")
        else:
            out.append(f"*default chose `{r.get('target')}` -- {r.get('why')}*  ")
        out.append(f"*{(r.get('evidence') or '').replace('|', chr(92) + '|')}*")
        out.append("")
    else:
        out.append(f"**{r['status']}** -- {r.get('why') or ''}")
        out.append("")
        out.append(f"| handcrafted |\n|---|\n| {right} |")
        out.append("")
    views = [v for v in r.get("views") or [] if v.get("png")]
    if views:
        out += ["## a closer look", "",
                "A few more lines each, typed into the same session. The text is what "
                "sellab answered.", ""]
        for v in views:
            if v.get("figure"):
                out += ["The picture on the gallery page:", ""]
            out += ["```sel", v["cmd"], "```", "",
                    v["text"].replace("|", chr(92) + "|"), "",
                    f'<img src="{v["png"]}" width="640">', ""]
    tex = math_for(repo, name, r.get("file"))
    if tex:
        out.append("```math\n" + tex + "\n```")
        out.append("")
    src_txt = sel_source(repo, name, r.get("file"))
    if src_txt:
        used = r.get("use")
        summary = (" (paste it into sellab -- the :use line fetches its data)"
                   if used else
                   " (paste it into sellab)" if r["status"] == "ok"
                   else " (needs its driver's data today)")
        out.append("<details><summary>the program" + summary + "</summary>")
        out.append("")
        out.append("```sel")
        if used:
            out.append(f":use {name}")
        out.append(src_txt)
        out.append("```")
        out.append("")
        out.append("</details>")
        out.append("")
    if r.get("data"):
        out.append(f"**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex={name})** "
                   "-- exported as data, not pixels: re-window, re-slice "
                   "and scrub them in the browser.")
        out.append("")
    arts = r.get("artifacts") or []
    if arts:
        out.append("## the artifact walk")
        out.append("")
        out.append("Every tensor this session produced, rendered the way "
                   "`:step` shows it (`:artifacts` lists them; `:rotate` "
                   "re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` "
                   "restyle).")
        out.append("")
        for a in arts:
            key, png, text = a.get("key"), a.get("png"), a.get("text") or ""
            if png:
                out.append(f"**`{key}`** -- {text}")
                out.append("")
                out.append(f'<img src="{png}" width="560">')
            else:
                out.append(f"**`{key}`** -- {text}")
            out.append("")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--check", default="")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--md-only", action="store_true",
                    help="rebuild README.md from the committed manifest")
    args = ap.parse_args()
    repo = sel_repo()
    order = gallery_order(repo)

    if args.md_only:
        manifest = json.loads((HERE / "manifest.json").read_text())
        enrich(manifest["rows"], repo)
        (HERE / "manifest.json").write_text(json.dumps(manifest, indent=1))
        (HERE / "README.md").write_text(build_md(manifest["rows"], repo))
        for r in manifest["rows"]:
            d = HERE / "files" / r["name"]
            d.mkdir(parents=True, exist_ok=True)
            (d / "README.md").write_text(build_example_md(r, repo))
        print("wrote examples/README.md and the example pages")
        return

    if args.check:
        names = [n for n in args.check.split(",") if n]
        manifest = json.loads((HERE / "manifest.json").read_text())
        want = {r["name"]: r for r in manifest["rows"]}
        with tempfile.TemporaryDirectory() as td:
            bad = 0
            for n in names:
                got = run_one(repo, n, pathlib.Path(td) / n)
                w = want.get(n)
                keys = ("status", "target", "kind")
                drew = lambda r: [(v["cmd"], bool(v["png"])) for v in r.get("views") or []]
                if w is None or any(got.get(k) != w.get(k) for k in keys) \
                        or drew(got) != drew(w):
                    bad += 1
                    print(f"DRIFT {n}: got "
                          f"{ {k: got.get(k) for k in keys} }, manifest "
                          f"{ {k: (w or {}).get(k) for k in keys} }")
                else:
                    print(f"ok {n}: {got['status']} {got.get('target')} "
                          f"{got.get('kind')}")
            sys.exit(1 if bad else 0)

    names = [n for n in args.only.split(",") if n] or order
    rows_by = {}
    with cf.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futs = {pool.submit(run_one, repo, n, HERE / "files" / n): n for n in names}
        for f in cf.as_completed(futs):
            r = f.result()
            rows_by[r["name"]] = r
            print(f"{r['name']}: {r['status']}"
                  + (f" ({r.get('why')})" if r["status"] != "ok" else
                     f" -- {r.get('target')} as {r.get('kind')}"))

    if args.only:                    # partial build: update, keep the rest
        manifest = json.loads((HERE / "manifest.json").read_text()) \
            if (HERE / "manifest.json").exists() else {"rows": []}
        kept = {r["name"]: r for r in manifest["rows"]}
        kept.update(rows_by)
        rows = [kept[n] for n in order if n in kept]
    else:
        rows = [rows_by[n] for n in order if n in rows_by]

    enrich(rows, repo)
    head = subprocess.run(["git", "-C", str(repo), "rev-parse", "--short", "HEAD"],
                          capture_output=True, text=True).stdout.strip()
    (HERE / "manifest.json").write_text(json.dumps(
        {"sel_commit": head, "rows": rows}, indent=1))
    (HERE / "README.md").write_text(build_md(rows, repo))
    for r in rows:
        d = HERE / "files" / r["name"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "README.md").write_text(build_example_md(r, repo))
    ok = sum(1 for r in rows if r["status"] == "ok")
    print(f"\n{ok}/{len(rows)} defaults drew; wrote examples/README.md, manifest.json")


if __name__ == "__main__":
    main()
