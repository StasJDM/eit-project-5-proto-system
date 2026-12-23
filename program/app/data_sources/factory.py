"""Construction of the configured EIT data source."""

from __future__ import annotations

from ..config import AppConfig, DataMode
from .base import DataSource
from .device import DeviceDataSource
from .json_file import JSONMeasurementDataSource
from .simulation import SimulationDataSource


_DEFAULT_FROMFILE_PLAYBACK_FPS = 11.0


class DataSourceUnavailableError(RuntimeError):
    """Raised when the selected source has no installed adapter."""


def create_data_source(config: AppConfig) -> DataSource:
    if config.data_mode is DataMode.SIMULATION:
        return SimulationDataSource(
            seed=config.simulation_seed,
            scenario=config.simulation_scenario,
            playback_speed=config.simulation_speed,
            respiratory_rate_bpm=config.simulation_respiratory_rate_bpm,
            duration_seconds=config.simulation_duration_seconds,
        )
    if config.data_mode is DataMode.FROMFILE:
        source = JSONMeasurementDataSource(
            config.fromfile_path,
            fallback_frame_rate_hz=config.fromfile_sample_rate_hz,
            simulated=True,
            restart_on_connect=True,
            loop_playback=True,
        )
        speed = config.fromfile_speed
        if speed is None:
            speed = _DEFAULT_FROMFILE_PLAYBACK_FPS / source.frame_rate_hz
        source.playback_speed = speed
        return source
    return DeviceDataSource(config.device_endpoint)

