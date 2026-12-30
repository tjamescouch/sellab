"""Write courses.json: the figure recipes the notebook page offers.

    python examples/viewer/make_courses.py

A static page cannot list a folder, so what is in courses/*/*/figures.txt
is listed here. tests/test_notebook.py fails when the list is out of date.
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
COURSES = HERE.parent.parent / "courses"

# the labs whose subject is a language model are not offered
LEFT_OUT = {
    "learning-from-first-principles/lab02-transformer",
    "learning-from-first-principles/lab03-grpo",
    "learning-from-first-principles/lab04-slowrl",
    "selections-and-solvers/lab04-hello",
}


def courses():
    labs = []
    for recipe in sorted(COURSES.glob("*/*/figures.txt")):
        lab = recipe.parent
        path = f"{lab.parent.name}/{lab.name}"
        if path in LEFT_OUT:
            continue
        title = (lab / "README.md").read_text().splitlines()[0].lstrip("# ")
        labs.append({
            "lab": path,
            "title": title,
            "sections": re.findall(r"^## (.+?)\s*$", recipe.read_text(), flags=re.M),
            "traces": sorted(p.relative_to(lab).as_posix() for p in lab.glob("**/*_traces.npz")),
        })
    return labs


if __name__ == "__main__":
    (HERE / "courses.json").write_text(json.dumps(courses(), indent=1) + "\n")
