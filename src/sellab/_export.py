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

A volume with entries that are not finite says so in its index entry:
`nonfinite` is the byte that marks them (255), and lo..hi is spread over
0..`levels` (254) instead of 0..255.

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


def _number(v: float):
    """JSON has no NaN or infinity: they are written as the words a browser's
    Number() reads back."""
    return v if np.isfinite(v) else (
        "NaN" if np.isnan(v) else "Infinity" if v > 0 else "-Infinity")


def _pack(v):
    """(index fields, bytes) of one array, reduced to its cap."""
    e = {"shape": list(v.shape)}
    if v.ndim == 0:
        e["value"] = _number(float(v))
        return e, b""
    full = list(v.shape)
    v = _decimate(v)
    e["shape"] = list(v.shape)
    if e["shape"] != full:
        # what is written is every k-th entry: say so, so that a reader
        # does not take the sample for the tensor
        e["of"] = full
    good = np.isfinite(v)
    finite = v[good]
    lo = float(finite.min()) if finite.size else 0.0
    hi = float(finite.max()) if finite.size else 1.0
    e["lo"], e["hi"] = lo, hi
    if v.ndim >= 3:
        scale = (hi - lo) or 1.0
        # a byte has no NaN: when one is needed, the last level is it, and
        # lo..hi has the levels below
        top = 255.0
        if not good.all():
            top = 254.0
            e["levels"], e["nonfinite"] = 254, 255
        q = np.clip((np.where(good, v, lo) - lo) / scale, 0.0, 1.0) * top
        data = np.where(good, q.round(), 255.0).astype(np.uint8)
        e["dtype"] = "uint8"
    else:
        data = v.astype("<f4")
        e["dtype"] = "float32"
    return e, np.ascontiguousarray(data).tobytes()


def _entry(i, key, art, out_dir, room=float("inf")):
    """(index entry, bytes written), or (None, 0) if it takes more than `room`."""
    v = np.asarray(art.value, dtype=np.float64)
    fields, data = _pack(v)
    if len(data) > room:
        return None, 0
    e = {"key": key, "origin": art.origin, "role": "artifact", **fields}
    if v.ndim == 0:
        return e, 0
    if art.axes and len(art.axes) == v.ndim:
        e["axes"] = [{"label": lab, "lo": a, "hi": b}
                     for (lab, a, b) in art.axes]
    fname = f"{i}-{_safe(key)}.bin"
    (out_dir / fname).write_bytes(data)
    e["file"] = fname
    return e, len(data)


class _OverBudget(Exception):
    """The picture alone would pass the byte budget."""


def export_walk(repl, out_dir, cap=40, budget=8 << 20):
    """Write the session's walk under out_dir; returns index dict.

    cap bounds the entry count and budget the total bytes: a tensor that
    would pass it is left out, whatever else still fits is written, and
    index["truncated"] counts what was left out. So one huge session
    cannot turn a gallery row into an archive -- but data is cheap next to
    pixels, so the caps sit far above the rendered walk's eight: a page
    shows eight pictures, the viewer can hold the whole session. A clean
    rebuild: stale files go first.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in list(out_dir.glob("*.bin")) + [out_dir / "index.json"]:
        if old.exists():
            old.unlink()
    index = {"default": None, "cmap": repl.cmap, "wl": repl.wl,
             "xlabel": None, "entries": []}
    spent = left = 0

    # the program's own picture first: it is the page's point
    s = repl.s
    if "picture" in s.names() and "picture" not in s.selections():
        try:
            y = np.asarray(s.eval("picture"), dtype=np.float64)
            fields, data = _pack(y)
            if len(data) > budget:
                raise _OverBudget
            said = " and ".join(repl._evidence_for("picture")[0].splitlines())
            e = {"key": "picture", "origin": "program" + (f", from {said}" if said else ""),
                 "role": "picture", **fields}
            if y.ndim:
                (out_dir / "picture.bin").write_bytes(data)
                e["file"] = "picture.bin"
            spent += len(data)
            if y.ndim and "picture_x" in s.names():
                x = np.asarray(s.eval("picture_x"), dtype=np.float64)
                if x.shape == y.shape:
                    data = _decimate(x).astype("<f4").tobytes()
                    if spent + len(data) <= budget:
                        (out_dir / "picture_x.bin").write_bytes(data)
                        e["x"] = "picture_x.bin"
                        spent += len(data)
            index["xlabel"] = repl._xaxis_label()
            index["entries"].append(e)
            index["default"] = "picture"
        except _OverBudget:
            left += 1
        except Exception as ex:
            index["entries"].append({"key": "picture", "role": "picture",
                                     "error": str(ex).splitlines()[0][:100]})

    items = sorted(repl.s.artifacts.items(),
                   key=lambda kv: 0 if kv[1].origin.startswith("solve") else 1)
    left += max(0, len(items) - cap)
    for i, (key, art) in enumerate(items[:cap]):
        try:
            e, nbytes = _entry(i, key, art, out_dir, budget - spent)
        except Exception as ex:
            e, nbytes = {"key": key, "role": "artifact",
                         "error": str(ex).splitlines()[0][:100]}, 0
        if e is None:
            left += 1
            continue
        spent += nbytes
        index["entries"].append(e)
        if index["default"] is None and "file" in e:
            index["default"] = key
    if left:
        index["truncated"] = left
    (out_dir / "index.json").write_text(json.dumps(index, indent=1, allow_nan=False))
    return index
