"""COM-port protocol used by the EIT client in device.cpp."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from struct import Struct
from time import monotonic
from typing import Any

from ..measurement_patterns import ADJACENT_16_PROTOCOL_ID, ADJACENT_CHANNEL_COUNT
from .base import DataSourceError, DataSourceTimeoutError
from .device import PROTOCOL_NAME, PROTOCOL_VERSION, DeviceProtocolError
from .json_contract import RawMeasurementFrame


_FRAME = Struct(f"<{ADJACENT_CHANNEL_COUNT}f")


class SerialDeviceTransport:
    """Map adapter lifecycle messages to the legacy serial wire protocol.

    Acknowledgements for lifecycle operations are local. Only the belt
    handshake has an acknowledgement on the wire.
    """

    def __init__(self, endpoint: str, timeout_seconds: float) -> None:
        port = endpoint.removeprefix("serial://")
        if not port or port == "/":
            raise DataSourceError("serial EIT endpoint must specify a port")
        try:
            from serial import Serial
        except ImportError as exc:
            raise DataSourceError("the serial EIT adapter requires pyserial") from exc

        self._port = Serial(baudrate=921600, timeout=timeout_seconds, write_timeout=timeout_seconds)
        self._port.port = port
        try:
            self._port.open()
        except (OSError, ValueError) as exc:
            self._port.close()
            raise DataSourceError(f"cannot open serial EIT port {port}: {exc}") from exc

        self._pending_command: dict[str, Any] | None = None
        self._configuration: bytes | None = None
        self._session_open = False
        self._frame_pending = False
        self._frame_buffer = bytearray()
        self._utc_anchor = datetime.now(timezone.utc)
        self._monotonic_anchor = monotonic()
        self.electrode_connection_verified = False
        self.next_sequence_number = 0
        self.poll_interval = 0.0

    def send(self, payload: dict[str, Any]) -> None:
        if payload["type"] == "stop":
            self._stop()
        else:
            self._pending_command = payload

    def receive(self, timeout_seconds: float) -> dict[str, Any] | RawMeasurementFrame:
        command = self._pending_command
        self._pending_command = None
        try:
            self._port.timeout = timeout_seconds
            self._port.write_timeout = timeout_seconds
            if command is None:
                return self._read_frame(timeout_seconds)
            kind = command["type"]
            if kind == "configure":
                self._configure(command["settings"])
            elif kind == "start" and not self._session_open:
                self._apply_configuration()
            return {
                "type": "ack", "command": kind,
                "protocol": PROTOCOL_NAME, "protocol_version": PROTOCOL_VERSION,
            }
        except OSError as exc:
            raise DataSourceError(f"serial EIT communication failed: {exc}") from exc

    def _configure(self, settings: dict[str, Any]) -> None:
        if (
            settings["belt_count"] != 1 or settings["electrode_count"] != 16
            or settings["measurement_protocol"] != ADJACENT_16_PROTOCOL_ID
        ):
            raise DeviceProtocolError("serial EIT requires one 16-electrode belt and 208 channels")
        frequency = settings["frequency_khz"]
        if frequency != int(frequency):
            raise DeviceProtocolError("serial EIT requires an integer frequency in kHz")
        parameters = f"1,1,{int(frequency)},{settings['current_ma']:.6f}\r\n".encode("ascii")
        if self._session_open and (
            parameters != self._configuration or not self.electrode_connection_verified
        ):
            self._stop()
        self._configuration = parameters
        if not self._session_open:
            self._apply_configuration()
        self.poll_interval = 1.0 / settings["frame_rate_hz"]

    def _apply_configuration(self) -> None:
        if self._configuration is None:
            raise DeviceProtocolError("configure the serial EIT device before starting it")
        self.electrode_connection_verified = False
        self._port.reset_input_buffer()
        self._session_open = True
        self._write(b"1\r\n")
        response = self._port.read(3)
        if response == b"424" and self._port.read(1) == b"2":
            raise DeviceProtocolError("serial EIT reports disconnected electrodes (4242)")
        if len(response) < 3:
            raise DataSourceTimeoutError("serial EIT belt handshake timed out")
        if response != b"7\r\n":
            raise DeviceProtocolError("invalid serial EIT belt acknowledgement")
        self._write(self._configuration)
        self.electrode_connection_verified = True

    def _read_frame(self, timeout_seconds: float) -> RawMeasurementFrame:
        if not self._session_open:
            raise DeviceProtocolError("serial EIT acquisition is not configured")
        deadline = monotonic() + timeout_seconds
        if not self._frame_pending:
            if self._port.in_waiting:
                raise DeviceProtocolError("unexpected bytes before serial EIT frame request")
            self._write(b"5\r\n")
            self._frame_pending = True

        self._port.timeout = max(0.0, deadline - monotonic())
        self._frame_buffer.extend(self._port.read(_FRAME.size - len(self._frame_buffer)))
        if len(self._frame_buffer) != _FRAME.size:
            # Keep the outstanding request across timeouts. A late reply must
            # never be mistaken for the reply to a second request.
            raise DataSourceTimeoutError("serial EIT frame timeout")
        if self._port.in_waiting:
            raise DeviceProtocolError(f"serial EIT returned more than {_FRAME.size} bytes for one frame")
        timestamp = self._utc_anchor + timedelta(seconds=monotonic() - self._monotonic_anchor)
        try:
            frame = RawMeasurementFrame(
                sequence_number=self.next_sequence_number,
                timestamp_utc=timestamp,
                channel_values=_FRAME.unpack(self._frame_buffer),
            )
        except ValueError as exc:
            raise DeviceProtocolError(f"invalid serial EIT frame: {exc}") from exc
        self._frame_pending = False
        self._frame_buffer.clear()
        self.next_sequence_number += 1
        return frame

    def _write(self, data: bytes) -> None:
        if self._port.write(data) != len(data):
            raise DataSourceError("incomplete serial EIT command write")

    def _stop(self) -> None:
        if not self._session_open:
            return
        self._frame_pending = False
        self._frame_buffer.clear()
        try:
            self._write(b"4\r\n")
        except OSError as exc:
            raise DataSourceError(f"serial EIT stop failed: {exc}") from exc
        self._session_open = False

    def close(self) -> None:
        try:
            self._stop()
        except DataSourceError:
            pass
        finally:
            self._port.close()
