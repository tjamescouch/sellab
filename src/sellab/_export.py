"""Export a session's artifact walk as data, not pixels.

The gallery's matplotlib renders freeze one view of each tensor; this
module writes the tensors themselves -- small binary files plus one
index.json -- so a browser (or anything else) can do the plotting
itself: scrub a volume, re-window an image, read a curve off a real
axis. The walk, the solve-first order, and the cap are the same ones
:step and the gallery renders use; what changes is only the sink.

Layout, per export directory:

    index.json            what there is, and how to read it
    <i>-<key>.bin         float32 (curves, images) or uint8 (volumes,
                          quantized against the recorded lo/hi), little
                          endian, C order

The program's own `picture` definition -- the convention the gallery
scores -- is exported first when it exists, with its `picture_x`
coordinate and `-- xaxis:` caption, and index.json names it as the
default view: an interactive page must open on the checked thing, not
on whatever slice flatters the chooser.
"""
import json
import re

import numpy as np

__all__ = ["export_walk"]

# per-axis sampling caps by rank: inspection fidelity, not an archive
_MAX_SIDE = {1: 4096, 2: 512}
_MAX_SIDE_VOL = 64


def _safe(key: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "_", key)


def _decimate(v: np.ndarray) -> np.ndarray:
    """Stride each axis down to its cap; endpoints survive striding."""
    cap = _MAX_SIDE.get(v.ndim, _MAX_SIDE_VOL)
    step = [max(1, -(-s // cap)) for s in v.shape]
    return v[tuple(slice(None, None, k) for k in step)]


def _entry(i, key, art, out_dir):
    v = np.asarray(art.value, dtype=np.float64)
    e = {"key": key, "origin": art.origin, "role": "artifact",
         "shape": list(v.shape)}
    if v.ndim == 0:
        e["value"] = float(v)
        return e, 0
    full = list(v.shape)
    v = _decimate(v)
    e["shape"] = list(v.shape)
    if e["shape"] != full:
        # what is written is every k-th entry: say so, so that a reader
        # does not take the sample for the tensor
        e["of"] = full
    finite = v[np.isfinite(v)]
    lo = float(finite.min()) if finite.size else 0.0
    hi = float(finite.max()) if finite.size else 1.0
    e["lo"], e["hi"] = lo, hi
    if art.axes and len(art.axes) == v.ndim:
        e["axes"] = [{"label": lab, "lo": a, "hi": b}
                     for (lab, a, b) in art.axes]
    if v.ndim >= 3:
        scale = (hi - lo) or 1.0
        q = np.clip((v - lo) / scale, 0.0, 1.0)
        data = np.ascontiguousarray((q * 255.0).round().astype(np.uint8))
        e["dtype"] = "uint8"
    else:
        data = np.ascontiguousarray(v.astype("<f4"))
        e["dtype"] = "float32"
    fname = f"{i}-{_safe(key)}.bin"
    (out_dir / fname).write_bytes(data.tobytes())
    e["file"] = fname
    return e, data.nbytes


def export_walk(repl, out_dir, cap=40, budget=8 << 20):
    """Write the session's walk under out_dir; returns index dict.

    cap bounds the entry count and budget the total bytes, so one huge
    session cannot turn a gallery row into an archive -- but data is
    cheap next to pixels, so the caps sit far above the rendered walk's
    eight: a page shows eight pictures, the viewer can hold the whole
    session. A clean rebuild: stale files go first.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in list(out_dir.glob("*.bin")) + [out_dir / "index.json"]:
        if old.exists():
            old.unlink()
    index = {"default": None, "cmap": repl.cmap, "wl": repl.wl,
             "xlabel": None, "entries": []}
    spent = 0

    # the program's own picture first: it is the page's point
    s = repl.s
    if "picture" in s.names() and "picture" not in s.selections():
        try:
            y = np.asarray(s.eval("picture"), dtype="<f4")
            e = {"key": "picture", "origin": "program", "role": "picture",
                 "shape": list(y.shape), "dtype": "float32",
                 "lo": float(np.nanmin(y)), "hi": float(np.nanmax(y)),
                 "file": "picture.bin"}
            (out_dir / "picture.bin").write_bytes(
                np.ascontiguousarray(y).tobytes())
            spent += y.nbytes
            if "picture_x" in s.names():
                x = np.asarray(s.eval("picture_x"), dtype="<f4")
                if x.shape == y.shape:
                    (out_dir / "picture_x.bin").write_bytes(
                        np.ascontiguousarray(x).tobytes())
                    e["x"] = "picture_x.bin"
                    spent += x.nbytes
            index["xlabel"] = repl._xaxis_label()
            index["entries"].append(e)
            index["default"] = "picture"
        except Exception:
            pass

    items = sorted(repl.s.artifacts.items(),
                   key=lambda kv: 0 if kv[1].origin.startswith("solve") else 1)
    for i, (key, art) in enumerate(items):
        if i >= cap or spent > budget:
            index["truncated"] = len(items) - i
            break
        try:
            e, nbytes = _entry(i, key, art, out_dir)
        except Exception as ex:
            e, nbytes = {"key": key, "role": "artifact",
                         "error": str(ex).splitlines()[0][:100]}, 0
        spent += nbytes
        index["entries"].append(e)
        if index["default"] is None and "file" in e:
            index["default"] = key
    (out_dir / "index.json").write_text(json.dumps(index, indent=1))
    return index
