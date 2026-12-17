# The scaffold's only claim: the packages import and their API surface
# exists. Each build-order step replaces a NotImplementedError here with
# real tests before shipping behaviour.
import pytest

import selplot
import sellab


def test_api_surface_exists():
    assert callable(selplot.describe)
    assert callable(selplot.plot)
    with pytest.raises(NotImplementedError):      # build order step 3
        selplot.plot(None)
    with pytest.raises(NotImplementedError):      # build order step 4
        sellab.Session()
