"""The dataloader registry: :use binds a named recipe's data (and starts)
so a pasted gallery program solves as written."""
import os
import pathlib

import numpy as np
import pytest

import sellab


def test_the_registry_lists_builtin_loaders_and_rejects_unknown_names():
    names = sellab.loader_names()
    for expected in ("ct", "turing", "pll", "video"):
        assert expected in names
    with pytest.raises(LookupError) as e:
        sellab.load_data("no-such-example")
    assert "register_loader" in str(e.value)


def test_use_binds_data_and_starts_from_a_registered_loader():
    sellab.register_loader(
        "_test_recipe",
        lambda: {"a": 3.0, "start x": np.array(2.5)})
    try:
        s = sellab.Session()
        s.define("fit = @[x] (x - a)^2\nfit via newton")
        bound, starts = s.use("_test_recipe")
        assert bound == ["a"] and starts == ["x"]
        w = s.run("fit")
        assert w.converged
        assert abs(float(np.asarray(w.values["x"])) - 3.0) < 1e-8
    finally:
        from sellab import _data
        _data.REGISTRY.pop("_test_recipe", None)


@pytest.mark.skipif(not os.environ.get("SEL_REPO"),
                    reason="needs a sel checkout (set SEL_REPO)")
def test_a_self_contained_gallery_paste_solves_with_no_loader():
    """nosecone carries its own H = 1.5 now; the paste needs no :use."""
    repo = pathlib.Path(os.environ["SEL_REPO"])
    src = (repo / "examples" / "files" / "nosecone" / "nosecone.sel").read_text()
    s = sellab.Session()
    s.define(src)
    w = s.run("cone")
    assert w.converged, w.note


def test_raytrace_and_teapot_load_what_their_programs_read():
    import pytest
    sellab = pytest.importorskip("sellab")
    from sellab import _data
    try:
        _data.sel_repo()
    except LookupError:
        pytest.skip("needs a sel checkout")
    ray, pot = _data.load("raytrace"), _data.load("teapot")
    assert len(ray["dx"]) == len(ray["red"]) == 32 * 32
    assert len(pot["dx"]) == pot["rows"] * pot["cols"]
    assert "stories" in sellab.loader_names()


def test_dicom_loads_a_real_slice_for_the_ct_program():
    pytest.importorskip("pydicom")
    from sellab import _data
    try:
        _data.sel_repo()
    except LookupError:
        pytest.skip("needs a sel checkout")
    d = _data.load("dicom")
    assert d["m"] == 64 and d["I"].shape == (90, len(d["s"]))
    assert _data.display_hints("dicom") == {"cmap": "gray"}
