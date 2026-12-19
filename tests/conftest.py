"""Shared test configuration."""
import pytest


@pytest.fixture(autouse=True)
def _close_figures():
    """pyplot keeps every figure until it is closed."""
    yield
    import matplotlib.pyplot as plt
    plt.close("all")
