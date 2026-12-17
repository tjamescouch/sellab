"""The dataloader registry: named recipes that hand a session the data
an example's program expects, so `:use <name>` makes the pasted program
from the gallery solve as written.

A loader is any callable returning a dict. Plain keys bind as data
(scalars or arrays); a key spelled "start <unknown>" sets that
unknown's starting iterate instead. Register your own with

    import sellab
    sellab.register_loader("mine", lambda: {"y": my_array})

The built-in loaders cover sel's examples whose data is built by their
drivers. Each one re-states the driver's recipe (or imports the
example's own reference.py, which single-sources it); the file-backed
ones need a sel checkout and look for it at $SEL_REPO, then at
../selection-calculus/sel and ~/dev/selection-calculus/sel.
"""
import importlib.util
import os
import pathlib
import sys

REGISTRY: dict = {}


def register(name, fn=None):
    """register("name", fn) or @register("name")."""
    if fn is None:
        return lambda f: register(name, f)
    REGISTRY[name] = fn
    return fn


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
    return sel_repo() / "examples" / name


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

@register("nosecone")
def _nosecone():
    return {"H": 1.5}


@register("optimizers")
def _optimizers():
    import numpy as np
    return {"p0": np.array([-1.5, 1.8])}


@register("bell")
def _bell():
    return {"bead": 0.75}


@register("trefoil")
def _trefoil():
    import numpy as np
    m, sigma = 120, 0.08
    t = np.linspace(0, 2 * np.pi, m, endpoint=False)
    return {"cx": 0.5 + 0.13 * (np.sin(t) + 2 * np.sin(2 * t)),
            "cy": 0.5 + 0.13 * (np.cos(t) - 2 * np.cos(2 * t)),
            "cz": 0.5 + 0.22 * (-np.sin(3 * t)),
            "s": sigma, "M": float(m)}


@register("wiener")
def _wiener():
    import numpy as np
    return {"T": 32, "zs": np.zeros(32)}      # hedge.sel, the page's row


@register("maxwell")
def _maxwell():
    import numpy as np
    r = _mod("maxwell")
    return {"om": 2 * np.pi * 2.0, "sg": 0.1, "Tend": 0.5,
            "eta": r.ETA, "eps": r.EPS}


@register("frontier")
def _frontier():
    r = _mod("frontier")
    mu, S, _ = r.instance(8)
    return {"N": 8, "mu": mu, "S": S, "rt": 0.0, "rf": 0.02}


@register("lqr")
def _lqr():
    r = _mod("lqr")
    return {"H": r.H, "A": r.A, "B": r.B, "Q": r.Q, "R": r.R,
            "Qf": r.QF, "x0": r.X0}


@register("vortex")
def _vortex():
    r = _mod("vortex")
    return {"gam": r.GAM, "nu_low": 0.25, "nu_mid": 0.06, "nu_high": 0.02}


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


@register("nls3d")
def _nls3d():
    r = _mod("nls3d")
    _name, L, A0, b0, d, _label = r.BRANCHES[0]
    return {"L": L, "A0": A0, "b0": b0, "d": d}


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


@register("ct")
def _ct():
    return dict(_mod("ct").make_data())


@register("video")
def _video():
    r = _mod("video")
    clip = r.make_clip(n=192, F=16)
    frames = clip[0]
    ix, iy, it = r.hs_terms(frames[0], frames[1])
    return {"Ix": ix, "Iy": iy, "It": it, "n": frames[0].shape[0],
            "lam": 0.02}


@register("circuit")
def _circuit():
    r = _mod("circuit")
    Br, sr, gr, Bd, sd = r.bridge_network()     # the page's row: bridge.sel
    return {"Br": Br, "sr": sr, "gr": gr, "Bd": Bd, "sd": sd,
            "mr": len(gr), "md": len(sd), "nf": 3,
            "isat": r.ISAT, "vt": r.VT}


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


@register("choreo")
def _choreo():
    import numpy as np
    k0 = 8                                       # the ladder's first rung
    A = np.zeros(k0)
    B = np.zeros(k0)
    A[0], B[1] = 1.2, 0.55                       # the Lissajous seed
    return {"n": 3, "K": k0, "M": 96, "soft": 1e-12,
            "start A": A, "start B": B}


@register("bec")
def _bec():
    import numpy as np
    r = _mod("bec")
    deg = 33
    ring = [(0.0, 0.0)] + [(2.3 * np.cos(2 * np.pi * k / 7),
                            2.3 * np.sin(2 * np.pi * k / 7))
                           for k in range(7)]

    def psi(x, y):
        amp = 0.32 * np.exp(-(x**2 + y**2) / 9.0)
        ph = np.zeros_like(x)
        for cx, cy in ring:
            ph = ph + np.arctan2(y - cy, x - cx)
            amp = amp * np.tanh(2.0 * np.sqrt((x - cx)**2 + (y - cy)**2))
        return amp, ph

    u0 = r.cheb_coeffs(lambda x, y: psi(x, y)[0] * np.cos(psi(x, y)[1]), deg)
    v0 = r.cheb_coeffs(lambda x, y: psi(x, y)[0] * np.sin(psi(x, y)[1]), deg)
    return {"omega": 0.88, "g": 80.0, "start u": u0, "start v": v0}
