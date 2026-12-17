"""The findings report's general test (17 Dec 2026): after ANY sequence
of edits, the session's answers must match a fresh sel.Program built
from the final source. Fuzzed on convex problems, where the minimum is
unique, so a stale or lost answer cannot hide behind a different local
optimum.

The shadow dict tracks what the final source IS after each random edit;
the session must agree with a program that only ever saw that source.
"""
import numpy as np
import pytest

import sel
from sellab import Session


def _final_source(shadow: dict[str, str]) -> str:
    return "\n".join(shadow.values())


# each op returns (name, line) and edits the shadow like a user would
def _ops(rng):
    def set_scalar(shadow):
        name = rng.choice(["a", "b"])
        v = round(float(rng.uniform(-2.0, 2.0)), 3)
        return name, f"{name} = {v}"

    def set_target(shadow):
        k = round(float(rng.uniform(0.1, 3.0)), 3)
        return "fit", f"fit = @[w: [3]] +[i] (({k} * w[i] - a)^2 + (w[i] - b)^2)"

    def add_helper(shadow):
        c = round(float(rng.uniform(-1.0, 1.0)), 3)
        return "g", f"g = @[z: [2]] +[i] ((z[i] - {c} * a)^2)"

    return [set_scalar, set_target, add_helper]


@pytest.mark.parametrize("seed", range(12))
def test_session_matches_a_fresh_program_after_random_edits(seed):
    rng = np.random.default_rng(seed)
    shadow = {"a": "a = 1.0", "b": "b = 0.5",
              "fit": "fit = @[w: [3]] +[i] ((w[i] - a)^2 + (w[i] - b)^2)"}
    s = Session()
    for line in shadow.values():
        s.define(line)
    ops = _ops(rng)
    for _ in range(5):
        name, line = ops[rng.integers(len(ops))](shadow)
        shadow[name] = line
        s.define(line)

    # the session's published answers, forced now
    got = {}
    for unknown, sel_name in [("fit", "w"), ("g", "z")]:
        if unknown in shadow:
            s.run(unknown)
            got[sel_name] = np.asarray(s.program.ev.value(s.eval(sel_name)),
                                       dtype=float)

    # a program that only ever saw the final source
    fresh = sel.Program(_final_source(shadow))
    for unknown, sel_name in [("fit", "w"), ("g", "z")]:
        if unknown in shadow:
            w = fresh.run(unknown)
            assert w.converged
            want = np.asarray(w.values[sel_name], dtype=float)
            np.testing.assert_allclose(got[sel_name], want, atol=1e-6,
                                       err_msg=f"{sel_name} after seed {seed}")
