import numpy as np
import pytest

from app.application.eeli_peep import analyze_eeli_peep


def test_eeli_peep_uses_pixel_reference_and_interpolates_crossing():
    result = analyze_eeli_peep(
        [20, 15, 10],
        [[[100, 50, 5]], [[95, 40, 0]], [[50, 55, 0]]],
        [40, 20, 5],
    )
    np.testing.assert_allclose(result.collapse_percent, [0, 10, 25])
    assert result.crossing == pytest.approx((40 / 3, 15))


@pytest.mark.parametrize(
    ("overdistension", "expected"),
    [
        ([50, 10, 0], (15, 10)),
        ([50, 30, 25], None),
        ([1, 0, 30], None),
        ([0, 10, 20], None),
    ],
)
def test_eeli_peep_reports_only_unique_crossings(overdistension, expected):
    result = analyze_eeli_peep([20, 15, 10], [100, 90, 80], overdistension)
    assert result.crossing == expected


def test_eeli_peep_requires_positive_reference():
    with pytest.raises(ValueError, match="positive reference"):
        analyze_eeli_peep([20, 10], [0, 0], [20, 0])
