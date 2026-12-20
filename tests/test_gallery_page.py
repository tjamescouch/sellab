"""The examples page shows every example, not a list of links: a picture from
sel and one from sellab in each row, and sellab's are files that exist."""
import json
import pathlib
import re

EXAMPLES = pathlib.Path(__file__).resolve().parent.parent / "examples"


def test_every_row_shows_both_pictures():
    rows = json.loads((EXAMPLES / "manifest.json").read_text())["rows"]
    page = (EXAMPLES / "README.md").read_text()
    parts = re.split(r"^### \[(\w+)\]", page, flags=re.M)
    sections = dict(zip(parts[1::2], parts[2::2]))
    assert set(sections) == {r["name"] for r in rows}
    for r in rows:
        shown = re.findall(r'<img src="([^"]+)"', sections[r["name"]])
        assert shown[0].endswith(f"/{r['name']}/{r['crafted']}"), r["name"]
        if r["status"] == "ok":
            assert shown[1:] == [f"files/{r['name']}/{r['face']}"]
            assert (EXAMPLES / shown[1]).exists(), shown[1]


def test_a_number_or_a_slice_gives_way_to_a_closer_look():
    rows = {r["name"]: r for r in json.loads((EXAMPLES / "manifest.json").read_text())["rows"]}
    assert rows["orbitals"]["face"] == "view-0.png"
    assert rows["soapfilm"]["face"] == "default.png"


def test_the_composed_figure_is_the_one_shown():
    text = (EXAMPLES / "figures.txt").read_text()
    rows = {r["name"]: r for r in json.loads((EXAMPLES / "manifest.json").read_text())["rows"]}
    for name in re.findall(r"(?m)^## (\w+)$", text):
        mine = [v for v in rows[name]["views"] if v.get("figure")]
        assert len(mine) == 1 and mine[0]["png"], f"{name}: figures.txt does not draw"
        assert rows[name]["face"] == mine[0]["png"], name
        assert mine[0]["cmd"] == re.split(r"(?m)^## ", text.split(f"## {name}\n")[1])[0].strip(), \
            f"{name}: figures.txt changed since the page was built"


def test_each_example_has_one_block_to_paste():
    """Data, program and picture lines together, in that order."""
    rows = {r["name"]: r for r in json.loads((EXAMPLES / "manifest.json").read_text())["rows"]}
    parts = re.split(r"^### \[(\w+)\]", (EXAMPLES / "README.md").read_text(), flags=re.M)
    for name, text in zip(parts[1::2], parts[2::2]):
        blocks = re.findall(r"```sel\n(.*?)\n```", text, re.S)
        assert len(blocks) <= 1, name
        figure = [v["cmd"] for v in rows[name].get("views") or [] if v.get("figure")]
        if figure:
            assert blocks[0].endswith("\n-- plotting code follows\n" + figure[0]), name
            assert blocks[0].startswith(f":use {name}\n") == bool(rows[name].get("use")), name


def test_every_program_has_its_formula():
    rows = json.loads((EXAMPLES / "manifest.json").read_text())["rows"]
    math = json.loads((EXAMPLES / "math.json").read_text())
    assert {r["name"] for r in rows if r.get("file")} <= set(math)


def test_every_default_picture_is_the_program_s_own_or_has_a_reason():
    rows = json.loads((EXAMPLES / "manifest.json").read_text())["rows"]
    reasons = json.loads((EXAMPLES / "defaults.json").read_text())
    default = {r["name"] for r in rows
               if r["status"] == "ok" and r.get("kind") != "picture"}
    assert default == set(reasons)
