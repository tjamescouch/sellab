"""Shared test configuration."""
import os

import pytest

# before anything imports matplotlib, and for the programs tests start too:
# a test never opens a window on the screen of whoever runs it
os.environ["MPLBACKEND"] = "Agg"


@pytest.fixture(autouse=True)
def _close_figures():
    """pyplot keeps every figure until it is closed."""
    yield
    import matplotlib.pyplot as plt
    plt.close("all")
