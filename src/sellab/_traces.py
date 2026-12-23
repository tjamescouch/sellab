"""Load scaled fixed-point and float traces written by sel2rtl (`*_traces.npz`).

Zero dependency on sel2rtl: reads standard `.npz` archives produced by
`sel2rtl.slice.build`.

Index convention:
- Recurrence traces (`includes_initial: true`) store the initial register
  state at index 0 and post-clock values at indices `1..steps` (length
  `steps + 1`), matching SEL's recurrence evaluation directly.
- Map / eval traces (`includes_initial: false`) store `steps` step outputs
  at indices `0..steps-1` (length `steps`).
"""
from __future__ import annotations

from dataclasses import dataclass, field
import json
import pathlib

import numpy as np

from ._image import Artifact


@dataclass
class TraceBundle:
    """Loaded traces ready to bind into a Session."""
    data: dict[str, np.ndarray] = field(default_factory=dict)
    artifacts: dict[str, Artifact] = field(default_factory=dict)
    runs: list[dict] = field(default_factory=list)
    summary: str = ""


def _verdict_line(meta: dict) -> str:
    fmt = meta.get("format", "fixed")
    err = meta.get("max_error_vs_sel")
    bound = meta.get("error_bound")
    bits = [f"{fmt}: built"]
    if err is not None and bound is not None:
        bits[0] += f", max error {err:.3g} (bound {bound:g})"
    stalled = meta.get("stalled") or {}
    for reg, info in stalled.items():
        clk = info.get("last_change_clock") if isinstance(info, dict) else info
        bits.append(f"{reg} stalled at clock {clk}")
    growing = meta.get("growing") or []
    if growing:
        bits.append(f"{', '.join(growing)} gap growing")
    return "; ".join(bits)


def read_traces(path: str | pathlib.Path) -> TraceBundle:
    """Read one `*_traces.npz` file or a directory of them.

    For each build of format `Qm.f` and register `r`, binds:
    - `r_qm_f`: always (unambiguous across all formats)
    - `r{f}`: when fraction bit-count `f` is unique among loaded files
    - `float_r`: float64 reference trace (aligned identically)
    - `r`: also bound when loading a single trace file
    """
    p = pathlib.Path(path).expanduser()
    if p.is_dir():
        files = sorted(p.glob("*_traces.npz"))
        if not files:
            raise LookupError(f"no *_traces.npz files in {p}")
    elif p.is_file():
        files = [p]
    else:
        raise FileNotFoundError(f"no trace file or directory at {p}")

    parsed = []
    for fp in files:
        with np.load(fp, allow_pickle=False) as z:
            if "_meta" not in z.files:
                raise ValueError(f"{fp.name} has no '_meta' entry (not a sel2rtl trace file)")
            meta = json.loads(str(z["_meta"].item()))
            arrs = {k: np.asarray(z[k], dtype=np.float64)
                    for k in z.files if k != "_meta"}
        parsed.append((fp, meta, arrs))

    parsed.sort(key=lambda item: (int(item[1].get("fraction", 0)),
                                  int(item[1].get("width", 0)),
                                  item[1].get("name", item[0].stem)))

    frac_counts: dict[int, int] = {}
    for _, meta, _ in parsed:
        f = int(meta.get("fraction", 0))
        frac_counts[f] = frac_counts.get(f, 0) + 1

    bundle = TraceBundle()
    single = len(parsed) == 1
    origins = set()
    lengths = set()

    for fp, meta, arrs in parsed:
        w = int(meta["width"])
        f = int(meta["fraction"])
        m = w - f
        name = meta.get("name", fp.stem)
        regs = meta.get("registers") or [k for k in arrs if not k.startswith("float.")]
        verdict = _verdict_line(meta)
        bundle.runs.append(meta)
        inc0 = bool(meta.get("includes_initial", True))
        origins.add(inc0)

        for r in regs:
            if r not in arrs:
                continue
            fixed = arrs[r]
            lengths.add(len(fixed))
            bundle.data[f"{r}_q{m}_{f}"] = fixed
            if frac_counts.get(f, 0) == 1:
                bundle.data[f"{r}{f}"] = fixed
            if single:
                bundle.data[r] = fixed
            bundle.artifacts[f"{name}.{r}"] = Artifact(
                f"{name}.{r}", fixed, origin=verdict)
            fk = f"float.{r}"
            if fk in arrs:
                flt = arrs[fk]
                bundle.data.setdefault(f"float_{r}", flt)
                bundle.artifacts[f"{name}.float.{r}"] = Artifact(
                    f"{name}.float.{r}", flt,
                    origin=f"float run ({meta.get('steps', len(flt))} clocks)")

    fmts = [r.get("format", "?") for r in bundle.runs]
    fmt_s = fmts[0] if len(fmts) == 1 else f"{fmts[0]}..{fmts[-1]}"
    if origins == {True}:
        conv = "index 0 = initial value"
    elif origins == {False}:
        conv = "index 0 = first step (no initial value)"
    else:
        conv = "mixed initial-value conventions"
    len_s = f", length {next(iter(lengths))}" if len(lengths) == 1 else ""
    bundle.summary = f"{len(bundle.runs)} trace(s) ({fmt_s}), {conv}{len_s}"
    return bundle


def load_traces(path: str | pathlib.Path) -> dict[str, np.ndarray]:
    """Return the bound data dict for one trace file or a directory of them."""
    return read_traces(path).data
