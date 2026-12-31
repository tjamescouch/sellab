"""The dataloader registry: named recipes that hand a session the data
an example's program expects, so `:use <name>` makes the pasted program
from the gallery solve as written.

A loader is any callable returning a dict. Plain keys bind as data
(scalars or arrays); a key spelled "start <unknown>" sets that
unknown's starting iterate instead. Register your own with

    import sellab
    sellab.register_loader("mine", lambda: {"y": my_array})

The built-in loaders cover only the examples whose data is a genuine
external artifact -- a sinogram, video frames, a training set, a noise
record, an rng-built market or instance. Everything expressible as a
formula lives in the example's own program as defaults; a loader that
merely restated numbers has no reason to exist. Loaders that read from
a sel checkout look for it at $SEL_REPO, then at
../selection-calculus/sel and ~/dev/selection-calculus/sel.
"""
import importlib.util
import os
import pathlib
import sys

REGISTRY: dict = {}
DISPLAY: dict = {}        # per-loader display hints, e.g. {"cmap": "gray"}


def register(name, fn=None, *, display=None):
    """register("name", fn) or @register("name"). An imaging dataset may
    carry display hints -- register("ct", fn, display={"cmap": "gray"})
    -- and :use applies them, so a CT slice comes up grey without being
    asked."""
    if fn is None:
        return lambda f: register(name, f, display=display)
    REGISTRY[name] = fn
    if display:
        DISPLAY[name] = dict(display)
    return fn


def display_hints(name) -> dict:
    return dict(DISPLAY.get(name, {}))


def names():
    return sorted(REGISTRY)


def load(name):
    if name not in REGISTRY:
        raise LookupError(
            f"no dataloader named '{name}' (loaded: {', '.join(names())}); "
            "register one with sellab.register_loader(name, fn)")
    return REGISTRY[name]()


def sel_repo() -> pathlib.Path:
    for cand in (os.environ.get("SEL_REPO"),
                 "../selection-calculus/sel",
                 pathlib.Path.home() / "dev" / "selection-calculus" / "sel"):
        if cand and (pathlib.Path(cand) / "examples").is_dir():
            return pathlib.Path(cand).resolve()
    raise LookupError(
        "this loader reads from a sel checkout; set SEL_REPO=/path/to/sel")


def example_dir(name) -> pathlib.Path:
    return sel_repo() / "examples" / "files" / name


def _mod(name, filename="reference.py"):
    """Import an example's own helper module under a unique name."""
    path = example_dir(name) / filename
    key = f"sellab_data_{name}_{filename.removesuffix('.py')}"
    if key in sys.modules:
        return sys.modules[key]
    spec = importlib.util.spec_from_file_location(key, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[key] = mod
    spec.loader.exec_module(mod)
    return mod


# ------------------------------------------------- the built-in recipes
# Each mirrors the example's run.py (constants restated from it) or
# calls the example's reference.py, which single-sources the recipe.

@register("frontier")
def _frontier():
    r = _mod("frontier")
    mu, S, _ = r.instance(8)
    return {"N": 8, "mu": mu, "S": S, "rt": 0.0, "rf": 0.02}


@register("paths")
def _paths():
    import numpy as np
    r = _mod("paths")
    n, seed = 32, 7
    c = r.make_cost(n, seed)
    goal = (n - 3, n - 3)
    V0 = np.full((n, n), 1e9)
    V0[goal] = 0.0
    M = np.ones((n, n))
    M[goal] = 0.0
    return {"c": c, "V0": V0, "M": M, "n": n, "K": 3 * n,
            "gi": goal[0], "gj": goal[1]}


@register("transport")
def _transport():
    import numpy as np

    def glyph_points(ch, n, seed):
        from matplotlib.font_manager import FontProperties
        from matplotlib.path import Path as MPath
        from matplotlib.textpath import TextPath
        tp = TextPath((0, 0), ch, size=100,
                      prop=FontProperties(family="DejaVu Sans"))
        comp = MPath.make_compound_path(*[MPath(p) for p in tp.to_polygons()])
        ext = tp.get_extents()
        rng = np.random.default_rng(seed)
        pts = np.empty((0, 2))
        while len(pts) < n:
            cand = rng.uniform([ext.x0, ext.y0], [ext.x1, ext.y1],
                               size=(4 * n, 2))
            pts = np.vstack([pts, cand[comp.contains_points(cand)]])
        pts = pts[:n] - pts[:n].mean(0)
        return pts / np.abs(pts).max()

    n, m = 2200, 1800
    X = glyph_points("@", n, seed=1)
    Y = glyph_points("\N{GREEK SMALL LETTER LAMDA}", m, seed=2)
    return {"X": X, "Y": Y, "a": np.ones(n) / n, "b": np.ones(m) / m,
            "eps": 0.01, "n": float(n), "m": float(m)}


@register("swarm")
def _swarm():
    import numpy as np
    r = _mod("swarm")
    data, line, _dmin, _ang, _ts = r.instance(24, 56, 0.98 * np.pi, 0.9)
    out = dict(data)
    out["start p"] = line
    return out


@register("grpo")
def _grpo():
    return dict(_mod("grpo", "variants.py").make_task())


@register("zoo")
def _zoo():
    import subprocess
    import numpy as np
    d = example_dir("zoo")
    if not (d / "data.npz").exists():
        subprocess.run([sys.executable, str(d / "make_data.py")], check=True)
    with np.load(d / "data.npz") as z:
        return {k: (z[k].item() if z[k].ndim == 0 else z[k]) for k in z.files}


@register("bilevel")
def _bilevel():
    import subprocess
    import numpy as np
    d = example_dir("bilevel")
    if not (d / "data.npz").exists():
        subprocess.run([sys.executable, str(d / "make_data.py")], check=True)
    with np.load(d / "data.npz") as z:
        return {k: (z[k].item() if z[k].ndim == 0 else z[k]) for k in z.files}


@register("pll")
def _pll():
    import numpy as np
    return {"nz": np.random.default_rng(0).normal(size=401) * 0.6,
            "k0": np.array([0.2, 0.01])}


@register("codec")
def _codec():
    import numpy as np
    r = _mod("codec")
    k, hid, s2 = 16, 96, 0.003
    p = r.PATCH
    img = r.load_image(None)
    xtr = r.patches(img, p // 2)
    xtr_c = xtr - xtr.mean(1, keepdims=True)
    eps = np.random.default_rng(0).normal(size=(len(xtr), k))
    return {"X": xtr_c, "Ns": eps, "R": len(xtr_c), "D": p * p,
            "Hh": hid, "K": k, "s2": s2}


@register("diffusion")
def _diffusion():
    r = _mod("diffusion")
    xin, yeps, _scale = r.build_training_data("8x8", n_rows=8192, seed=7)
    return {"Xin": xin, "Yeps": yeps, "Din": xin.shape[1],
            "Dout": yeps.shape[1]}


@register("ct", display={"cmap": "gray"})
def _ct():
    return dict(_mod("ct").make_data())


@register("xray")
def _xray():
    """The committed seed-0 measurement set, plus the loose smoothing
    weight run.py solves first; the stiff weight is one `lam = 1000.0`
    edit away (the example's point is that both certify)."""
    import numpy as np
    z = np.load(example_dir("xray") / "xray.npz")
    return {"Ev": z["E"], "kram": z["kram"], "lines": z["lines"],
            "KA": z["KA"], "KC": z["KC"], "mA": z["m_al"], "mC": z["m_cu"],
            "sg": float(z["sigma"]), "K": int(z["E"].size), "lam": 30.0}


@register("video")
def _video():
    r = _mod("video")
    clip = r.make_clip(n=192, F=16)
    frames = clip[0]
    ix, iy, it = r.hs_terms(frames[0], frames[1])
    return {"Ix": ix, "Iy": iy, "It": it, "n": frames[0].shape[0],
            "lam": 0.02}


@register("turing")
def _turing():
    import numpy as np
    r = _mod("turing")
    n = 128
    U0, V0 = r.seeded_start(
        n, [(n // 2, n // 2), (20, 30), (100, 90), (30, 100), (95, 25)],
        seed=0)
    return {"n": n, "U0": U0, "V0": V0, "dt": 1.0, "Du": 0.16, "Dv": 0.08,
            "f": 0.0367, "k": 0.0649, "T": 3500, "T0": 2000, "W": 25,
            "th0": np.array([0.05, 0.05])}      # the mitosis regime


@register("slowrl")
def _slowrl():
    """The slow-pathway example's routing table: GRPO learns it in
    run.py; the loader hands the pasted program its round-0 policy --
    uniform over the admissible blocks (whole blocks strictly in the
    past), zero elsewhere."""
    import numpy as np
    L, K, B = 24, 6, 4
    pi = np.zeros((L, K))
    for i in range(L):
        adm = [b for b in range(K) if (b + 1) * B - 1 < i]
        for b in adm:
            pi[i, b] = 1.0 / len(adm)
    return {"PI": pi}


@register("raytrace")
def _raytrace():
    r = _mod("raytrace")
    d = r.rays(32)
    out = dict(zip(("dx", "dy", "dz"), d.T))
    out |= dict(zip(("red", "green", "blue"), r.picture(r.TRUE, d).T))
    out |= dict(zip(("lx", "ly", "lz"), map(float, r.LIGHT)))
    return out


@register("teapot", display={"cmap": "gray"})
def _teapot():
    cols, rows = 320, 240
    dx, dy, dz = _mod("teapot").rays(cols, rows).T
    return {"dx": dx, "dy": dy, "dz": dz, "rows": rows, "cols": cols}


@register("stories")
def _stories():
    """TinyStories, split and held out as run.py does; sel downloads the
    text the first time."""
    import numpy as np
    from sel import data as seldata
    with open(seldata.fetch("tinystories"), encoding="utf-8") as fh:
        text = _mod("stories").normalize(fh.read())
    vocab = sorted(set(text))
    index = {c: i for i, c in enumerate(vocab)}
    ids = np.array([index[c] for c in text], dtype=np.int32)
    L, hold = 128, 262144
    te = ids[-hold:]
    ks = np.arange(256) * ((hold - L - 1) // 256)
    return {"Str": ids[:-hold], "V": len(vocab),
            "Xte": np.stack([te[k:k + L] for k in ks]),
            "Yte": np.stack([te[k + 1:k + L + 1] for k in ks])}


@register("dicom", display={"cmap": "gray"})
def _dicom():
    """A real CT slice, scanned again as the example's run.py does it; the
    program to paste is ct.sel. Reads pydicom's bundled CT_small.dcm."""
    try:
        from pydicom.data import get_testdata_file
    except ImportError:
        raise LookupError("this loader reads a DICOM file; "
                          "pip install pydicom") from None
    here = str(example_dir("dicom"))
    before = sys.modules.pop("reference", None)
    sys.path.insert(0, here)             # run.py says `import reference`
    try:
        run = _mod("dicom", "run.py")
    finally:
        sys.path.remove(here)
        sys.modules.pop("reference", None)
        if before is not None:
            sys.modules["reference"] = before
    return run.setup(get_testdata_file("CT_small.dcm"), 64, 90, 2e4)[0]
