"""First-class fixed-point builds and format sweeps over sel2rtl (optional extra `sellab[rtl]`).

Zero hard dependency on sel2rtl: `sel2rtl.slice` is imported lazily only when
`:fixed` / `Session.fixed()` / `Session.fixed_sweep()` is called.
"""
from __future__ import annotations

import contextlib
from dataclasses import dataclass, field
import io
import pathlib
import re
import tempfile

import numpy as np

from ._image import Artifact
from ._traces import read_traces


def _import_slice():
    try:
        from sel2rtl import slice as sl
        return sl
    except ImportError:
        raise ImportError(
            "fixed-point builds require sel2rtl: install with pip install 'sellab[rtl]' "
            "or install sel2rtl from a checkout") from None


def parse_qformat(text: str) -> tuple[int, int]:
    """Parse 'Qm.n' -> (width=m+n, fraction=n)."""
    m = re.fullmatch(r"[Qq](\d+)\.(\d+)", text.strip())
    if not m:
        raise ValueError(f"'{text}' is not a fixed-point format like Q8.16")
    ibits, frac = int(m.group(1)), int(m.group(2))
    if ibits < 1 or ibits + frac < 2:
        raise ValueError(f"format Q{ibits}.{frac} needs at least 1 integer bit and width >= 2")
    return ibits + frac, frac


def parse_call(call: str) -> tuple[str, list[str]]:
    """Parse 'rosen(d)' -> ('rosen', ['d'])."""
    m = re.fullmatch(r"([A-Za-z_]\w*)\s*\(([^)]*)\)", call.strip())
    if not m:
        raise ValueError(f"'{call}' is not a function call like rosen(d)")
    fn = m.group(1)
    args = [a.strip() for a in m.group(2).split(",") if a.strip()]
    return fn, args


def _default_register(session, fn_name: str) -> str | None:
    """Inspect `fn(...) = expr` in the session to find the returned register name."""
    try:
        import sel.nodes as N
        from sel.parser import parse
        for st in parse(session.source):
            if isinstance(st, N.Def) and st.name == fn_name:
                if isinstance(st.body, N.Name):
                    return st.body.id
    except Exception:
        pass
    return None


@dataclass
class FixedRun:
    """Result of compiling and running one SEL function at one Qm.n format."""
    name: str
    call: str
    format: str
    width: int
    fraction: int
    status: str                          # "built" or "refused"
    register: str = ""
    steps: int = 0
    error_bound: float = 0.05
    max_error_vs_sel: float | None = None
    max_error_vs_float: dict[str, float] = field(default_factory=dict)
    stalled: dict[str, int] = field(default_factory=dict)
    growing: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    message: str = ""                    # refusal message when refused
    traces: dict[str, np.ndarray] = field(default_factory=dict)
    float_traces: dict[str, np.ndarray] = field(default_factory=dict)
    includes_initial: bool = True
    verilog: str = ""                    # the module, as sel2rtl wrote it

    @property
    def is_refused(self) -> bool:
        return self.status != "built"

    def verdict_line(self) -> str:
        if self.is_refused:
            short = self.message.split(";")[0] if self.message else "refused"
            return f"{self.name}: REFUSED -- {short}"
        bits = [f"{self.name}: built, max error {self.max_error_vs_sel:.3g} "
                f"(bound {self.error_bound:g})"]
        for reg, clk in self.stalled.items():
            bits.append(f"{reg} stalled at clock {clk}")
        if self.growing:
            bits.append(f"{', '.join(self.growing)} gap growing")
        return "; ".join(bits)


@dataclass
class FixedSweepResult:
    """Result of sweeping fraction bits across a fixed-point build."""
    call: str
    fracs: list[int]
    runs: list[FixedRun]
    metric: str                          # "stall" or "error"
    register: str
    ref_expr: str | None = None
    refs: list[float] = field(default_factory=list)

    def values(self) -> tuple[list[float | None], list[bool], list[bool]]:
        """Return (ys, built_mask, beyond_mask) for plotting.

        For `stall`: built-and-stalled has y = clock, beyond = False;
        built-and-never-stalled has y = steps, beyond = True;
        refused has y = None.
        For `error`: built has y = error, beyond = False; refused has y = None.
        """
        ys: list[float | None] = []
        built: list[bool] = []
        beyond: list[bool] = []
        for r in self.runs:
            if r.is_refused:
                ys.append(None)
                built.append(False)
                beyond.append(False)
            elif self.metric == "stall":
                clk = r.stalled.get(self.register)
                if clk is None:
                    ys.append(float(r.steps))
                    built.append(True)
                    beyond.append(True)
                else:
                    ys.append(float(clk))
                    built.append(True)
                    beyond.append(False)
            else:
                val = r.max_error_vs_float.get(self.register, r.max_error_vs_sel)
                ys.append(float(val) if val is not None else None)
                built.append(True)
                beyond.append(False)
        return ys, built, beyond

    def summary(self) -> str:
        n_built = sum(not r.is_refused for r in self.runs)
        n_ref = len(self.runs) - n_built
        parts = [f"{self.call} over frac={self.fracs[0]}..{self.fracs[-1]} "
                 f"({len(self.runs)} formats): {n_built} built"]
        if n_ref:
            parts.append(f"{n_ref} refused")
        if self.metric == "stall":
            stalled = [f"Q{r.width - r.fraction}.{r.fraction}@{r.stalled[self.register]}"
                       for r in self.runs if not r.is_refused and self.register in r.stalled]
            unstalled = [f"Q{r.width - r.fraction}.{r.fraction}"
                         for r in self.runs if not r.is_refused and self.register not in r.stalled]
            if stalled:
                parts.append(f"stalled({self.register}): " + ", ".join(stalled))
            if unstalled:
                parts.append("no stall in run: " + ", ".join(unstalled))
        return "; ".join(parts)


def _stream_data(session, stream_names: list[str]) -> tuple[dict, int]:
    data = {}
    steps = None
    for s in stream_names:
        if s in session.data:
            arr = np.asarray(session.data[s], dtype=np.float64)
        else:
            try:
                arr = np.asarray(session.program.ev.value(session.eval(s)), dtype=np.float64)
            except Exception:
                raise ValueError(
                    f"stream '{s}' is not bound; set it with :data {s}=... or define it") from None
        if arr.ndim == 0:
            raise ValueError(f"stream '{s}' is a scalar; a stream needs a sequence of values")
        data[s] = arr.tolist()
        steps = len(data[s]) if steps is None else min(steps, len(data[s]))
    return data, int(steps or 1)


def run_fixed(session, call: str, fmt: str | tuple[int, int], *,
              bound: float = 0.05, register: str | None = None,
              publish: bool = True) -> FixedRun:
    """Compile and run `call` (e.g. 'rosen(d)') at fixed-point format `fmt` ('Q8.16')."""
    sl = _import_slice()
    fn, streams = parse_call(call)
    w, f = parse_qformat(fmt) if isinstance(fmt, str) else (int(fmt[0]), int(fmt[1]))
    m = w - f
    qname = f"Q{m}.{f}"
    run_name = f"{fn}@{qname}"
    build_name = f"{fn}_q{m}_{f}"

    stream_map, steps = _stream_data(session, streams)
    reg = register or _default_register(session, fn) or "x"

    sc = {
        "name": build_name,
        "function": fn,
        "streams": streams,
        "format": {"width": w, "fraction": f},
        "float_check": {"call": call, "register": reg, "max_error": float(bound)},
    }
    said = io.StringIO()
    with tempfile.TemporaryDirectory(prefix="sellab_fixed_") as td:
        out = pathlib.Path(td)
        src_path = out / f"{fn}.sel"
        src_path.write_text(session.source)
        try:
            with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
                rep = sl.build(src_path, sc, out, stream_map)
        except sl.Refuse as exc:            # its verdict; a crash is not one
            run = FixedRun(
                name=run_name, call=call, format=qname, width=w, fraction=f,
                status="refused", register=reg, steps=steps, error_bound=float(bound),
                message=str(exc),
            )
            if publish:
                session._fixed_runs[run_name] = run
            return run

        trace_file = out / f"{build_name}_traces.npz"
        traces: dict[str, np.ndarray] = {}
        float_traces: dict[str, np.ndarray] = {}
        includes_initial = True
        if trace_file.exists():
            bundle = read_traces(trace_file)
            if bundle.runs:
                includes_initial = bool(bundle.runs[0].get("includes_initial", True))
            with np.load(trace_file, allow_pickle=False) as z:
                for k in z.files:
                    if k == "_meta":
                        continue
                    if k.startswith("float."):
                        float_traces[k.split(".", 1)[1]] = np.asarray(z[k], dtype=np.float64)
                    else:
                        traces[k] = np.asarray(z[k], dtype=np.float64)

        module = out / f"{build_name}.v"
        st_raw = rep.get("stalled", {})
        stalled = {k: int(v["last_change_clock"]) for k, v in st_raw.items()}
        growing = sorted(rep.get("error_trend", {}).get("growing", ()))
        notes = [ln for ln in said.getvalue().splitlines()
                 if ln.startswith("note:") and "18x18" not in ln]
        run = FixedRun(
            name=run_name,
            call=call,
            format=qname,
            width=w,
            fraction=f,
            status="built",
            register=reg,
            steps=int(rep["steps"]),
            error_bound=float(rep["error_bound"]),
            max_error_vs_sel=float(rep["max_error_vs_sel"]),
            max_error_vs_float={k: float(v) for k, v in rep.get("max_error_vs_float", {}).items()},
            stalled=stalled,
            growing=growing,
            notes=notes,
            traces=traces,
            float_traces=float_traces,
            includes_initial=includes_initial,
            verilog=module.read_text() if module.exists() else "",
        )

    if publish:
        session._fixed_runs[run_name] = run
        verdict = run.verdict_line()
        for rname, arr in run.traces.items():
            session.set_data(f"{rname}_q{m}_{f}", arr)
            session.set_data(f"{rname}{f}", arr)
            session.artifacts[f"{run_name}.{rname}"] = Artifact(
                f"{run_name}.{rname}", arr, origin=verdict)
        for rname, flt in run.float_traces.items():
            session.set_data(f"float_{rname}", flt)
            session.artifacts[f"{run_name}.float.{rname}"] = Artifact(
                f"{run_name}.float.{rname}", flt, origin=f"float run ({run.steps} clocks)")
    return run


def _eval_ref(session, expr: str, frac: int, width: int) -> float:
    from sel.parser import parse_expr
    p = session.program
    env = p.scope.child({"frac": float(frac), "width": float(width),
                         "int_bits": float(width - frac)})
    val = np.asarray(p.ev.value(p.ev.eval(parse_expr(expr), env)), dtype=float)
    if val.ndim:
        raise ValueError(f"reference '{expr}' has shape {val.shape}; expected a scalar")
    return float(val)


def sweep_fixed(session, call: str, fracs, *, int_bits: int = 8,
                width: int | None = None, bound: float = 0.05,
                register: str | None = None, metric: str = "stall",
                ref: str | None = None, publish: bool = True) -> FixedSweepResult:
    """Sweep fraction bit counts and collect stall clocks or errors."""
    fn, _ = parse_call(call)
    reg = register or _default_register(session, fn) or "x"
    frac_list = [int(f) for f in fracs]
    runs = []
    refs = []
    for f in frac_list:
        w = int(width) if width is not None else int(int_bits) + f
        r = run_fixed(session, call, (w, f), bound=bound, register=reg, publish=publish)
        runs.append(r)
        if ref is not None:
            refs.append(_eval_ref(session, ref, f, w))
    return FixedSweepResult(
        call=call, fracs=frac_list, runs=runs, metric=metric,
        register=reg, ref_expr=ref, refs=refs,
    )


def draw_fixed(run: FixedRun):
    """Draw a single fixed-point run, with the build verdict in the title (red on refusal)."""
    import matplotlib.pyplot as plt

    if run.is_refused:
        fig, ax = plt.subplots(figsize=(8.4, 3.0), dpi=120)
        ax.axis("off")
        ax.set_title(run.verdict_line(), color="#d62728", fontsize=11, fontweight="bold")
        ax.text(0.5, 0.5, run.message or "build refused", ha="center", va="center",
                wrap=True, fontsize=10, color="#d62728", transform=ax.transAxes)
        fig.tight_layout()
        return fig

    reg = run.register if run.register in run.traces else next(iter(run.traces))
    fixed = run.traces[reg]
    flt = run.float_traces.get(reg)
    clocks = np.arange(len(fixed)) if run.includes_initial else np.arange(1, len(fixed) + 1)
    fig, axs = plt.subplots(1, 2, figsize=(11.4, 4.2), dpi=120)

    if flt is not None:
        axs[0].plot(clocks, flt, label="float", linewidth=1.6)
    axs[0].plot(clocks, fixed, label=run.format, linewidth=1.6, linestyle="--")
    if reg in run.stalled:
        clk = run.stalled[reg]
        axs[0].axvline(clk, color="#d62728", linestyle=":", linewidth=1.1,
                       label=f"stall @ {clk}")
    axs[0].set_xlabel("clock")
    axs[0].set_ylabel(reg)
    axs[0].legend(frameon=False, fontsize=9)
    axs[0].grid(True, alpha=0.25)

    if flt is not None:
        gap = np.abs(fixed - flt)
        pos = np.where(gap > 0, gap, np.nan)
        axs[1].plot(clocks, pos, linewidth=1.5, label=f"|{reg} - float|")
        if reg in run.stalled:
            axs[1].axvline(run.stalled[reg], color="#d62728", linestyle=":", linewidth=1.1)
        if np.isfinite(pos).any():
            axs[1].set_yscale("log")
        axs[1].set_xlabel("clock")
        axs[1].set_ylabel(f"|{reg} - float|")
        axs[1].grid(True, alpha=0.25)
    else:
        axs[1].axis("off")

    warn = bool(run.stalled or run.growing)
    fig.suptitle(run.verdict_line(), fontsize=10,
                 color="#c05600" if warn else None)
    fig.tight_layout()
    return fig


def draw_fixed_sweep(sweep: FixedSweepResult):
    """Draw a format sweep (stall clock or error vs fraction bits, plus optional ref line)."""
    import matplotlib.pyplot as plt

    ys, built, beyond = sweep.values()
    xs = np.asarray(sweep.fracs, dtype=float)
    fig, ax = plt.subplots(figsize=(8.0, 4.5), dpi=120)

    ok_x = [x for x, y, b, by in zip(xs, ys, built, beyond) if b and not by and y is not None]
    ok_y = [y for y, b, by in zip(ys, built, beyond) if b and not by and y is not None]
    if ok_x:
        label = (f"stall({sweep.register})" if sweep.metric == "stall"
                 else f"error({sweep.register})")
        ax.plot(ok_x, ok_y, "-o", linewidth=1.8, markersize=6, label=label)

    top_x = [x for x, y, b, by in zip(xs, ys, built, beyond) if b and by and y is not None]
    top_y = [y for y, b, by in zip(ys, built, beyond) if b and by and y is not None]
    if top_x:
        ax.scatter(top_x, top_y, marker="^", s=64, facecolors="none", edgecolors="C0",
                   linewidths=1.6, zorder=4, label=f"no stall within {int(top_y[0])} clocks")

    ref_x = [x for x, b in zip(xs, built) if not b]
    if ref_x:
        ref_y = [0.0] * len(ref_x) if sweep.metric == "stall" else [
            min(ok_y) * 0.5 if ok_y else 1e-6] * len(ref_x)
        ax.scatter(ref_x, ref_y, marker="x", s=64, color="#d62728", linewidths=1.8,
                   zorder=5, label="refused")

    if sweep.refs:
        ax.plot(xs, sweep.refs, "--", color="gray", linewidth=1.4,
                label=f"ref: {sweep.ref_expr}")

    ax.set_xlabel("fraction bits")
    if sweep.metric == "stall":
        ax.set_ylabel(f"stall clock ({sweep.register})")
    else:
        ax.set_ylabel(f"max error ({sweep.register})")
        if ok_y and all(v > 0 for v in ok_y):
            ax.set_yscale("log")
        if sweep.runs:
            ax.axhline(sweep.runs[0].error_bound, color="#d62728", linestyle=":",
                       linewidth=1.1, label=f"bound {sweep.runs[0].error_bound:g}")

    ax.set_title(sweep.summary(), fontsize=10)
    ax.title.set_parse_math(False)
    ax.legend(frameon=False, fontsize=9)
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    return fig


def parse_fixed_command(text: str) -> dict:
    """Parse `:fixed` / `:add fixed` arguments.

    Single build:
        rosen(d) Q8.16 [bound=0.05] [reg=x]
    Format sweep:
        rosen(d) frac=12..28 (9) [int=8] [width=W] [bound=0.05] [plot stall(x)] [ref expr]
        rosen(d) frac=[12, 16, 20, 24] [int=8] [plot error(x)]
    """
    s = text.strip()
    m_call = re.match(r"([A-Za-z_]\w*\s*\([^)]*\))\s+(.+)$", s)
    if not m_call:
        raise ValueError(
            "usage: :fixed fn(stream) Q8.16 [bound=0.05]  OR  "
            ":fixed fn(stream) frac=12..28 (9) [int=8] [plot stall(x)] [ref expr]")
    call = m_call.group(1).strip()
    rest = m_call.group(2).strip()

    ref = None
    m_ref = re.search(r"\s+ref\s+(.+)$", rest)
    if m_ref:
        ref = m_ref.group(1).strip()
        rest = rest[:m_ref.start()].strip()

    plot_spec = None
    m_plot = re.search(r"\s+plot\s+(.+)$", rest)
    if m_plot:
        plot_spec = m_plot.group(1).strip()
        rest = rest[:m_plot.start()].strip()

    bound = 0.05
    int_bits = 8
    width = None
    register = None

    def _pop_kv(src: str, key: str):
        m = re.search(rf"(?:^|\s){key}=([^\s]+)", src)
        if not m:
            return src, None
        return (src[:m.start()] + " " + src[m.end():]).strip(), m.group(1)

    rest, v = _pop_kv(rest, "bound")
    if v is not None:
        bound = float(v)
    rest, v = _pop_kv(rest, "max_error")
    if v is not None:
        bound = float(v)
    rest, v = _pop_kv(rest, "int")
    if v is not None:
        int_bits = int(v)
    rest, v = _pop_kv(rest, "width")
    if v is not None:
        width = int(v)
    rest, v = _pop_kv(rest, "reg")
    if v is not None:
        register = v

    m_sweep = re.fullmatch(
        r"frac\s*=\s*(?:\[([^\]]+)\]|(\d+)\s*\.\.\s*(\d+)(?:\s*\(\s*(\d+)\s*\))?)",
        rest.strip(),
    )
    if m_sweep:
        if m_sweep.group(1) is not None:
            fracs = [int(x.strip()) for x in m_sweep.group(1).split(",") if x.strip()]
        else:
            a, b = int(m_sweep.group(2)), int(m_sweep.group(3))
            if m_sweep.group(4) is not None:
                n = int(m_sweep.group(4))
                fracs = [int(round(v)) for v in np.linspace(a, b, n)]
            else:
                step = 1 if b >= a else -1
                fracs = list(range(a, b + step, step))
        metric = "stall"
        if plot_spec:
            mp = re.fullmatch(r"(stall|error)(?:\s*\(\s*([A-Za-z_]\w*)\s*\))?", plot_spec)
            if not mp:
                raise ValueError(
                    f"unknown plot metric '{plot_spec}' (use stall(reg) or error(reg))")
            metric = mp.group(1)
            if mp.group(2):
                register = mp.group(2)
        return {
            "kind": "sweep", "call": call, "fracs": fracs, "int_bits": int_bits,
            "width": width, "bound": bound, "register": register,
            "metric": metric, "ref": ref,
        }

    parse_qformat(rest)
    return {
        "kind": "single", "call": call, "fmt": rest.strip(),
        "bound": bound, "register": register,
    }

