from dataclasses import replace
from datetime import datetime, timedelta, timezone

import numpy as np

from app.application.aeration import AerationAlgorithmParameters
from app.application.rvd import calculate_rvd
from app.domain import DataQuality, EITFrame
from app.reconstruction.geometry import geometry_profile


def test_rvd_interpolates_crossings_and_keeps_anatomical_orientation():
    parameters = AerationAlgorithmParameters(peak_detection_method="legacy")
    profile = geometry_profile("adult_ellipse")
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    frames = []
    for index in range(120):
        phase = abs((index % 50) - 25) / 25
        image = np.empty((24, 32))
        for rows, columns, delay in (
            (slice(0, 12), slice(16, 32), 0.21),
            (slice(0, 12), slice(0, 16), 0.41),
            (slice(12, 24), slice(16, 32), 0.61),
            (slice(12, 24), slice(0, 16), 0.81),
        ):
            image[rows, columns] = 2 + np.interp(phase, (0, delay, 1), (0, 0.4, 1))
        frames.append(EITFrame(
            sequence_number=index,
            timestamp_utc=start + timedelta(seconds=index / parameters.sample_rate_hz),
            belt_index=0,
            global_impedance=phase,
            roi_impedance=(phase,) * 8,
            reconstructed_delta_z=tuple(map(tuple, image.tolist())),
            quality=DataQuality.VALID,
            simulated=True,
        ))

    assert calculate_rvd(tuple(frames[25:49]), parameters, profile) is None
    result = calculate_rvd(tuple(frames), parameters, profile)
    assert result is not None
    np.testing.assert_allclose(result.regional_delays, (21, 41, 61, 81), atol=1)
    assert np.isnan(result.pixel_delays[0, 0])
    assert not result.pixel_delays.flags.writeable
    assert calculate_rvd(tuple(frames), parameters, profile.with_lungs_enabled(False)) is None

    frames[5] = replace(frames[5], global_impedance=1000)
    after_artifact = calculate_rvd(tuple(frames), parameters, profile)
    assert after_artifact is not None
    assert after_artifact.regional_delays == result.regional_delays
