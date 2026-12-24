"""The gallery's page is a REPL on sel2metal's browser build. It must offer
every row of the manifest, and hold none back: one with a measured time
says it, one without carries a warning and the tensors exported here to
show if the solve fails or is stopped."""
import json
import pathlib

EXAMPLES = pathlib.Path(__file__).resolve().parent.parent / "examples"
VIEWER = EXAMPLES / "viewer"


def _examples():
    return json.loads((VIEWER / "examples.json").read_text())


def test_the_page_and_the_module_it_loads_are_there():
    for name in ["index.html", "repl.mjs", "session.mjs", "pretty.mjs", "plots.mjs", "worker.mjs",
                 "figure.mjs", "figure-script.mjs", "data.mjs",
                 "sel2metal.mjs", "sel2metal-wasm.mjs", "sel2metal-wasm.wasm",
                 "sel2metal-webgpu.mjs", "sel2metal-webgpu.wasm", "THIRD-PARTY-NOTICES.md"]:
        assert (VIEWER / name).stat().st_size > 0, name
    assert (VIEWER / "sel2metal-wasm.wasm").read_bytes()[:4] == b"\0asm"
    assert './repl.mjs' in (VIEWER / "index.html").read_text()


def test_every_row_of_the_manifest_is_offered():
    rows = json.loads((EXAMPLES / "manifest.json").read_text())["rows"]
    offered = {e["name"] for e in _examples()}
    assert {r["name"] for r in rows} <= offered


def test_an_example_has_a_time_or_a_warning_and_tensors_to_fall_back_on():
    for e in _examples():
        assert e["section"] and e["about"], e["name"]
        assert e["program"].endswith(".sel"), e["name"]
        if "seconds" in e:
            assert e["seconds"] >= 0 and e["program"].endswith(".sel"), e["name"]
            assert "warn" not in e
        else:
            # not held back: it runs with a warning, and falls back to these
            assert e["warn"] and e["label"], e["name"]
            index = EXAMPLES / "viewer" / e["data"] / "index.json"
            entries = json.loads(index.read_text())["entries"]
            assert entries, e["name"]
            for entry in entries:
                if "file" in entry:
                    assert (index.parent / entry["file"]).exists(), entry["file"]


def test_an_example_with_a_figure_script_names_one_that_exists():
    """The page puts the script under the program; it is sellab's own, in
    figures.txt, the one run_one.py draws the gallery's pictures from."""
    import re
    def drawn(path):
        return set(re.findall(r"^## (\w+)", path.read_text(), flags=re.M))
    files = {"../figures.txt": drawn(EXAMPLES / "figures.txt"),
             "./figures.txt": drawn(EXAMPLES / "viewer" / "figures.txt")}
    with_script = [e for e in _examples() if "script" in e]
    assert len(with_script) >= 60
    for e in with_script:
        assert e["name"] in files[e["script"]], e["name"]
    # the viewer's own file only fills gaps: sellab's script wins where there is one
    assert not files["./figures.txt"] & files["../figures.txt"]
