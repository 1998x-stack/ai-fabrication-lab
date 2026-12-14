import pytest
from scripts.calibration import generate

@pytest.mark.parametrize("size", [10, 20, 40])
def test_exports(size, tmp_path):
    step, stl = generate(size, tmp_path)
    assert step.stat().st_size > 0
    assert stl.stat().st_size > 0

@pytest.mark.parametrize("size", [0, -1, 41, float("nan")])
def test_bad_size(size, tmp_path):
    with pytest.raises(ValueError):
        generate(size, tmp_path)
