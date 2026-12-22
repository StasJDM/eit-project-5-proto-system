from dataclasses import replace
from struct import pack
from time import monotonic, sleep
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from app.config import AppConfig, DataMode
from app.container import ApplicationContainer
from app.data_sources import DataSourceError, DataSourceState, DeviceProtocolError, TimestampSource
from app.data_sources.factory import create_data_source
from app.domain import AcquisitionSettings, Patient
from app.measurement_patterns import DISJOINT_ADJACENT_PATTERN


CHANNELS = (1.25, -2.5) + tuple(map(float, range(206)))
FRAME = pack("<208f", *CHANNELS)


class EmulatedPort:
    def __init__(self, *, reply=b"7\r\n", frame=FRAME, split_at=None):
        self.reply = reply
        self.frame = frame
        self.split_at = split_at
        self.commands = []
        self.buffer = bytearray()
        self.baudrate = None
        self.is_open = False

    @property
    def in_waiting(self):
        return len(self.buffer)

    def open(self):
        self.is_open = True

    def close(self):
        self.is_open = False

    def reset_input_buffer(self):
        self.buffer.clear()

    def write(self, data):
        self.commands.append(data)
        if data == b"1\r\n":
            self.buffer.extend(self.reply)
        elif data == b"5\r\n":
            self.buffer.extend(self.frame)
        return len(data)

    def read(self, size):
        if size == len(FRAME) and self.split_at is not None:
            size = self.split_at
            self.split_at = None
        result = bytes(self.buffer[:size])
        del self.buffer[:size]
        return result


def build_serial_source(port, mode="real"):
    config = AppConfig.from_env({"EIT_DATA_MODE": mode, "EIT_DEVICE_ENDPOINT": "serial://COM3"})
    assert config.data_mode is DataMode.DEVICE
    source = create_data_source(config)

    def open_port(**settings):
        port.baudrate = settings.pop("baudrate")
        return port

    with patch.dict("sys.modules", {"serial": SimpleNamespace(Serial=open_port)}):
        source.connect()
    return source


def test_serial_queries_one_complete_binary_frame_even_after_a_partial_read():
    port = EmulatedPort(split_at=17)
    source = build_serial_source(port)
    try:
        source.configure(AcquisitionSettings(
            injection_frequency_khz=100, injection_current_ma=2.5, sample_rate_hz=2
        ))
        source.start()
        first = source.read_frame()
        assert first.channel_values == CHANNELS
        assert first.timestamp_source is TimestampSource.SYNTHESIZED
        assert not first.simulated
        assert source.electrode_connection_verified()
        assert source.electrode_contact_levels() is None
        source.stop()
        assert port.commands == [b"1\r\n", b"1,1,100,2.500000\r\n", b"5\r\n", b"4\r\n"]
        source.start()
        resumed = source.read_frame()
        assert resumed.sequence_number == first.sequence_number + 1
        assert resumed.timestamp_utc > first.timestamp_utc
    finally:
        source.disconnect()
    assert port.port == "COM3"
    assert port.baudrate == 921600
    assert not port.is_open


def test_serial_rejects_an_unsupported_pattern_and_disconnected_electrodes():
    port = EmulatedPort(reply=b"4242\r\n7\r\n")
    source = build_serial_source(port, mode="device")
    try:
        settings = AcquisitionSettings()
        with pytest.raises(DeviceProtocolError, match="208 channels"):
            source.configure(replace(settings, measurement_pattern=DISJOINT_ADJACENT_PATTERN))
        assert port.commands == []
        with pytest.raises(DeviceProtocolError, match="disconnected electrodes"):
            source.configure(settings)
        assert not source.electrode_connection_verified()
    finally:
        source.disconnect()
    assert not port.is_open


@pytest.mark.parametrize("payload", [FRAME + b"!", pack("<208f", float("nan"), *CHANNELS[1:])])
def test_serial_does_not_publish_corrupt_frames(payload):
    source = build_serial_source(EmulatedPort(frame=payload))
    try:
        source.configure(AcquisitionSettings())
        source.start()
        with pytest.raises(DeviceProtocolError):
            source.read_frame()
        assert source.state is DataSourceState.FAILED
    finally:
        source.disconnect()


def test_serial_does_not_request_another_frame_after_a_truncated_response():
    port = EmulatedPort(frame=FRAME[:-7])
    source = build_serial_source(port)
    try:
        source.configure(AcquisitionSettings())
        source.start()
        with pytest.raises(DataSourceError, match="serial EIT frame timeout"):
            source.read_frame()
        assert source.state is DataSourceState.FAILED
        assert port.commands.count(b"5\r\n") == 1
    finally:
        source.disconnect()


def test_real_study_records_binary_measurements_through_the_normal_workflow(tmp_path):
    config = AppConfig.from_env({
        "EIT_DATA_MODE": "real",
        "EIT_DEVICE_ENDPOINT": "serial://COM3",
        "EIT_DATABASE_PATH": str(tmp_path / "eit.sqlite3"),
        "EIT_RAW_DATA_DIR": str(tmp_path / "frames"),
        "EIT_EXPORT_DIR": str(tmp_path / "exports"),
        "EIT_LOG_PATH": str(tmp_path / "eit.jsonl"),
    })
    ports = []

    def open_port(**settings):
        port = EmulatedPort()
        ports.append(port)
        return port

    with patch.dict("sys.modules", {"serial": SimpleNamespace(Serial=open_port)}):
        container = ApplicationContainer.build(config)
        try:
            patient = Patient(external_id="SERIAL-1")
            container.repositories.patients.save(patient)
            lifecycle = container.study_lifecycle
            lifecycle.select_patient(patient.id)
            study = lifecycle.create_study()
            lifecycle.prepare()
            container.monitoring_controller.start()
            container.monitoring.prime(2)
            received = container.monitoring.acquisition_metrics.received_frames
            container.monitoring_controller.pause()
            container.monitoring_controller.resume()
            deadline = monotonic() + 2.0
            while not container.monitoring.acquisition_metrics.received_frames and monotonic() < deadline:
                sleep(0.01)
            session_id = lifecycle.current_session.id
            container.monitoring_controller.stop()
            frames = container.recording_store.load(study.id, session_id)
            assert len(frames) > received >= 2
            assert all(frame.channel_values == CHANNELS and not frame.simulated for frame in frames)
            assert all(left.sequence_number < right.sequence_number for left, right in zip(frames, frames[1:]))
        finally:
            container.shutdown()
    assert all(not port.is_open for port in ports)
