"""Volumes cut on any plane and compared whole, and an export that keeps
its byte budget and marks what is not a number."""
import json
import pathlib
import shutil
import subprocess

import matplotlib

matplotlib.use("Agg")

import numpy as np  # noqa: E402
import pytest  # noqa: E402

pytest.importorskip("sel")

from sellab import Repl, _image  # noqa: E402
from sellab._export import export_walk  # noqa: E402
from sellab._image import compare  # noqa: E402

def oblique(*a):
    return _image.oblique(*a)


ROOT = pathlib.Path(__file__).resolve().parent.parent


def volume(shape=(4, 5, 6)):
    r = Repl()
    vol = np.random.default_rng(0).normal(size=shape)
    r.s.set_data("vol", vol)
    r.feed(":step vol")
    return r, vol


def shown(r):
    return np.ma.filled(r.last_fig.axes[0].images[0].get_array().astype(float), np.nan)


# ------------------------------------------------------------------- slicing

@pytest.mark.parametrize("axis", [0, 1, 2])
def test_slice_scrolls_any_axis_without_a_rotate(axis, capsys):
    r, vol = volume()
    n = vol.shape[axis]
    r.feed(f":slice axis {axis}")
    assert np.array_equal(shown(r), np.take(vol, n // 2, axis))
    r.feed(":slice -")
    assert np.array_equal(shown(r), np.take(vol, n // 2 - 1, axis))
    r.feed(f":slice axis {axis} 99")                       # clamps
    assert np.array_equal(shown(r), np.take(vol, n - 1, axis))
    assert f"slice {n - 1}/{n - 1}" in capsys.readouterr().out
    r.feed(":slice off")
    assert len([a for a in r.last_fig.axes if a.images]) >= 3


@pytest.mark.parametrize("axis", [0, 1, 2])
def test_an_oblique_cut_along_an_axis_is_that_axis_slice(axis):
    vol = np.random.default_rng(1).normal(size=(5, 7, 4 + axis % 2 * 2 + 1))
    n = np.eye(3)[axis]
    for d in (-1, 0, 1):
        assert np.allclose(oblique(vol, n, d),
                           np.take(vol, vol.shape[axis] // 2 + d, axis))


def test_an_oblique_cut_of_a_linear_field_is_exact():
    i, j, k = np.indices((9, 12, 10)).astype(float)
    vol = 2 * i - 3 * j + 5 * k
    n = np.array([1.0, 2.0, -0.5])
    half = (np.array(vol.shape) - 1) / 2
    u = n / np.linalg.norm(n)
    cut = oblique(vol, n, 1.0)
    # the field is linear, so the plane's centre has the centre's value
    # and its steps are the gradient's part in the plane
    g = np.array([2.0, -3.0, 5.0])
    good = np.isfinite(cut)
    assert good.any() and not good.all()                    # corners fall outside
    d0, d1 = np.diff(cut, axis=0), np.diff(cut, axis=1)
    s0, s1 = np.nanmean(d0), np.nanmean(d1)
    assert np.allclose(d0[np.isfinite(d0)], s0) and np.allclose(d1[np.isfinite(d1)], s1)
    assert s0 ** 2 + s1 ** 2 == pytest.approx(g @ g - (g @ u) ** 2)
    row, col = (np.array(cut.shape) - 1) / 2
    r0, c0 = np.argwhere(good)[0]
    assert cut[r0, c0] - s0 * (r0 - row) - s1 * (c0 - col) == pytest.approx(
        g @ (half + u))


def test_the_prompt_cuts_across_a_direction(capsys):
    r, vol = volume((8, 8, 8))
    r.feed(":slice across 1, 1, 0")
    assert "oblique cut across (1, 1, 0), +0" in capsys.readouterr().out
    assert np.allclose(shown(r), oblique(vol, (1, 1, 0)), equal_nan=True)
    r.feed(":slice +")
    assert np.allclose(shown(r), oblique(vol, (1, 1, 0), 1), equal_nan=True)
    r.feed(":slice across 1,1,0 -99")                      # clamps inside
    assert np.isfinite(shown(r)).any()
    before = r.last_fig
    r.feed(":slice across 0,0,0")
    assert "not all zero" in capsys.readouterr().out and r.last_fig is before


def test_a_hole_in_a_volume_does_not_spread_past_its_voxel():
    vol = np.ones((5, 5, 5))
    vol[2, 2, 2] = np.nan
    assert np.isnan(oblique(vol, (1, 0, 0))).sum() == 1
    assert np.isnan(oblique(vol, (1, 0, 0), 1)).sum() == 0


# ------------------------------------------------------------------- compare

@pytest.mark.parametrize("shape", [(4, 5, 6), (2, 4, 5, 6)])
def test_compare_takes_volumes_whole(shape):
    a = np.random.default_rng(2).normal(size=shape)
    b = a.copy()
    worst = (1, 3, 2, 4)[-len(shape):] if len(shape) == 4 else (3, 2, 4)
    b[worst] += 7.0
    b[(0,) * len(shape)] -= 1.0
    fig, said = compare(a, b)
    assert "largest difference 7" in said
    assert f"RMS {np.sqrt(np.mean((a - b) ** 2)):.4g}" in said
    k = worst[:-2]
    assert np.array_equal(fig.axes[0].images[0].get_array(), a[k])
    assert f"a[{', '.join(map(str, k))}]" in fig.axes[0].get_title()


# -------------------------------------------------------------------- export

def index(d):
    def no(word):
        raise ValueError(f"{word} is not JSON")
    return json.loads((d / "index.json").read_text(), parse_constant=no)


def size(d):
    return sum(p.stat().st_size for p in d.glob("*.bin"))


def test_the_export_stays_inside_its_budget_and_counts_what_it_left(tmp_path):
    r = Repl()
    for k, n in enumerate((100, 200, 50, 10)):
        r.s.set_data(f"v{k}", np.arange(float(n)))
    export_walk(r, tmp_path, budget=700)                   # 400, 800, 200, 40 bytes
    ix = index(tmp_path)
    assert [e["key"] for e in ix["entries"]] == ["data.v0", "data.v2", "data.v3"]
    assert ix["truncated"] == 1 and size(tmp_path) == 640
    export_walk(r, tmp_path, cap=2)
    ix = index(tmp_path)
    assert len(ix["entries"]) == 2 and ix["truncated"] == 2


def test_a_large_picture_is_reduced_and_says_so(tmp_path):
    r = Repl()
    for ln in ("picture[i: 0..9999] = i / 2\n"
               "picture_x[i: 0..9999] = 3.0 * i\n").splitlines():
        r.feed(ln)
    r.flush()
    export_walk(r, tmp_path)
    e = index(tmp_path)["entries"][0]
    assert e["role"] == "picture" and e["of"] == [10000] and e["shape"][0] <= 4096
    y, x = (np.fromfile(tmp_path / e[k], "<f4") for k in ("file", "x"))
    assert y.shape == x.shape == tuple(e["shape"]) and np.allclose(x, 6 * y)


def holed():
    vol = np.linspace(-3.0, 5.0, 60).reshape(3, 4, 5)
    vol[0, 0, 1], vol[1, 2, 3], vol[2, 3, 4] = np.nan, np.inf, -np.inf
    r = Repl()
    r.s.set_data("vol", vol)
    r.s.set_data("whole", np.linspace(0.0, 1.0, 8).reshape(2, 2, 2))
    r.s.set_data("gap", np.array([1.0, np.nan, 3.0]))
    r.s.set_data("nothing", np.nan)
    return r, vol


def test_a_volume_marks_every_entry_that_is_not_finite(tmp_path):
    r, vol = holed()
    export_walk(r, tmp_path)
    by = {e["key"]: e for e in index(tmp_path)["entries"]}
    e = by["data.vol"]
    q = np.fromfile(tmp_path / e["file"], np.uint8).reshape(vol.shape)
    assert np.array_equal(q == e["nonfinite"], ~np.isfinite(vol))
    back = e["lo"] + q / e["levels"] * (e["hi"] - e["lo"])
    ok = np.isfinite(vol)
    assert np.max(np.abs(back - vol)[ok]) <= (e["hi"] - e["lo"]) / 2 / e["levels"] + 1e-12
    assert "nonfinite" not in by["data.whole"]
    assert np.isnan(float(by["data.nothing"]["value"]))


def test_the_viewer_reads_the_marks(tmp_path):
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    r, vol = holed()
    export_walk(r, tmp_path)
    script = f"""
      import {{ readFileSync }} from "node:fs";
      import {{ bindings, decode }} from "{(ROOT / 'examples/viewer/data.mjs').as_uri()}";
      const dir = {json.dumps(str(tmp_path))};
      const text = readFileSync(dir + "/index.json", "utf8");
      const bin = async (f) => {{ const b = readFileSync(dir + "/" + f);
        return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); }};
      const e = JSON.parse(text).entries.find((e) => e.key === "data.vol");
      const v = Array.from(decode(e, await bin(e.file)), (x) => Number.isFinite(x) ? x : null);
      const b = await bindings(text, [], bin);
      console.log(JSON.stringify({{ v, names: b.names, left: b.left }}));
    """
    out = subprocess.run([node, "--input-type=module", "-e", script],
                         capture_output=True, text=True, check=True).stdout
    got = json.loads(out)
    v = np.array(got["v"], dtype=float).reshape(vol.shape)
    assert np.array_equal(np.isnan(v), ~np.isfinite(vol))
    # a number that is not one is not handed to a program as 0
    assert got["names"] == ["whole"]
    assert {k["name"]: k["why"] for k in got["left"]} == {
        "vol": "3 of its 60 numbers are not finite",
        "gap": "1 of its 3 numbers are not finite",
        "nothing": "it is not a finite number"}


# --------------------------------------------------------------- fixed point

def test_save_keeps_a_fixed_builds_verilog(tmp_path, capsys):
    pytest.importorskip("sel2rtl.slice")
    r = Repl()
    for ln in ("acc(d) = x", "  where x[t: 0..8] = x[t-1] / 2 + d[t-1]", "        x[0] = 0", "",
               "d[t: 0..7] = 0.25", ""):
        r.feed(ln)
    r.flush()
    out = tmp_path / "acc.v"
    r.feed(f":save {out}")
    assert not out.exists()
    r.feed(":fixed acc(d) Q8.8")
    r.feed(f":save {out}")
    assert "module acc_q8_8" in out.read_text(), capsys.readouterr().out
