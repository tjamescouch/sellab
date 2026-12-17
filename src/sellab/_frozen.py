"""Store-independent snapshots of solved function values.

sel's ChebFn/ChebNFn read their coefficients through the *calling*
evaluator's store, so publishing a solved function object into a rebuilt
Program makes the new evaluator read an uninitialized slot -- silently
zero. A FrozenFn bakes the coefficients in at snapshot time: any
evaluator can call it and gets the solved function, bit-for-bit.
"""
from __future__ import annotations

import jax.numpy as jnp
from sel.values import Fn, clenshaw


class FrozenFn(Fn):
    def __init__(self, inner, coefficients):
        self.inner = inner
        self.name = getattr(inner, "name", "?")
        self.c = jnp.asarray(coefficients)

    def call(self, ev, args):
        inner = self.inner
        if hasattr(inner, "domains"):              # ChebNFn: tensor product
            ts = tuple(jnp.asarray(ev.value(t), dtype=jnp.float64) for t in args)
            return inner.at(self.c, ts)
        (t,) = args                                # ChebFn: one axis
        t = jnp.asarray(ev.value(t), dtype=jnp.float64)
        x = (2.0 * t - inner.a - inner.b) / (inner.b - inner.a)
        return clenshaw(self.c, x)

    def slots(self, ev):
        return []

    def __repr__(self):
        return f"<published solution {self.name} (snapshot)>"


def freeze(value):
    """A published value from a witness, made safe for a new Program:
    function values become FrozenFns, everything else an array."""
    inner = getattr(value, "fn", None)
    if inner is not None and hasattr(value, "coefficients"):
        return FrozenFn(inner, value.coefficients)
    if callable(value):
        return None                                 # nothing safe to freeze
    return jnp.asarray(value)
