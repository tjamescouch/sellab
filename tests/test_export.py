"""The data export behind the interactive viewer: the walk's tensors
land as binaries a browser can read back bit-for-bit, the program's
own picture is the named default view, and volumes quantize against
their recorded range."""
import json

import matplotlib

matplotlib.use("Agg")

import numpy as np  # noqa: E402
import pytest  # noqa: E402

sel = pytest.importorskip("sel")

from sellab import Repl  # noqa: E402
from sellab._export import export_walk  # noqa: E402


def feed_block(r, text):
    for line in text.splitlines():
        r.feed(line)
    r.flush()


def test_picture_is_the_default_and_roundtrips(tmp_path):
    r = Repl()
    feed_block(r, """
h0 = @[u0: R -> R]
  int[x: 0..1] (u0(x) - x)^2
h0 via newton disc u0: cheb(8)
-- xaxis: t  (seconds)
picture[i: 0..40] = 2.0 * (i / 40)
picture_x[i: 0..40] = 3.0 * i / 40
""")
    r.feed("h0")
    r.flush()
    assert r.last_witness.converged

    idx = export_walk(r, tmp_path)
    on_disk = json.loads((tmp_path / "index.json").read_text())
    assert on_disk["default"] == "picture"
    assert on_disk["xlabel"] == "t  (seconds)"

    pic = next(e for e in on_disk["entries"] if e["role"] == "picture")
    y = np.fromfile(tmp_path / pic["file"], dtype="<f4")
    assert y.shape == (41,)
    assert abs(float(y[-1]) - 2.0) < 1e-6
    x = np.fromfile(tmp_path / pic["x"], dtype="<f4")
    assert abs(float(x[-1]) - 3.0) < 1e-6

    # the solved function sampled on its own domain, float32, exact
    solved = next(e for e in on_disk["entries"]
                  if e["origin"].startswith("solve"))
    v = np.fromfile(tmp_path / solved["file"], dtype="<f4")
    assert v.shape == tuple(solved["shape"])
    art = r.s.artifacts[solved["key"]]
    assert np.allclose(v, np.asarray(art.value, dtype="<f4").ravel())
    assert solved["axes"][0]["lo"] == 0.0 and solved["axes"][0]["hi"] == 1.0
    assert idx == on_disk


def test_volume_quantizes_against_its_recorded_range(tmp_path):
    r = Repl()
    vol = np.linspace(-3.0, 5.0, 4 * 5 * 6).reshape(4, 5, 6)
    r.s.set_data("vol", vol)
    export_walk(r, tmp_path)
    on_disk = json.loads((tmp_path / "index.json").read_text())
    e = next(x for x in on_disk["entries"] if x["key"] == "data.vol")
    assert e["dtype"] == "uint8" and e["shape"] == [4, 5, 6]
    q = np.fromfile(tmp_path / e["file"], dtype=np.uint8).reshape(4, 5, 6)
    back = e["lo"] + q / 255.0 * (e["hi"] - e["lo"])
    assert float(np.max(np.abs(back - vol))) < (e["hi"] - e["lo"]) / 255.0

    # a rebuild starts clean: no stale binaries survive
    r2 = Repl()
    r2.s.set_data("only", np.arange(3.0))
    export_walk(r2, tmp_path)
    kept = {p.name for p in tmp_path.glob("*.bin")}
    assert all("vol" not in k for k in kept)


def test_a_decimated_tensor_records_the_shape_it_was_sampled_from(tmp_path):
    """A matrix wider than the cap is written reduced; the index must say
    so, or a reader (the viewer binds exported data back into a program)
    takes the sample for the tensor. Both endpoints stay in the sample."""
    from types import SimpleNamespace
    from sellab._export import _entry
    big = SimpleNamespace(value=np.arange(3 * 1024.0).reshape(3, 1024), origin="data", axes=None)
    e, nbytes = _entry(0, "data.X", big, tmp_path)
    assert e["shape"] == [3, 512] and e["of"] == [3, 1024]
    got = np.fromfile(tmp_path / e["file"], dtype="<f4").reshape(3, 512)
    assert got[0, 0] == 0.0 and got[0, -1] == 1023.0
    assert got[-1, -1] == 3 * 1024.0 - 1
    small = SimpleNamespace(value=np.arange(3 * 512.0).reshape(3, 512), origin="data", axes=None)
    e, _ = _entry(1, "data.Y", small, tmp_path)
    assert e["shape"] == [3, 512] and "of" not in e
