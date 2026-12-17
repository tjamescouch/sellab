# The packages import and expose their API. Implemented behaviour is
# covered by test_describe / test_session / test_plot.
import selplot
import sellab


def test_api_surface_exists():
    assert callable(selplot.describe)
    assert callable(selplot.plot)
    assert callable(selplot.spec)
    assert callable(sellab.Session)
    assert callable(sellab.Repl)
