"""Shared UI counters synchronized with the current monitoring session."""

from __future__ import annotations

from PySide6.QtCore import QCoreApplication, QObject, QTimer, Signal
from .application.session_clock import SessionClockService, SessionClockSnapshot


def fmt_duration(total_s: int) -> str:
    h = total_s // 3600
    m = (total_s % 3600) // 60
    s = total_s % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


class SessionTimers(QObject):
    """Singleton: единый источник времени для всех экранов."""

    updated = Signal(str, str, bool, bool)  # EIT and ES times, then their limit states
    alarms_changed = Signal(bool, bool)

    _instance: SessionTimers | None = None

    @classmethod
    def instance(cls, parent: QObject | None = None) -> SessionTimers:
        if cls._instance is None:
            # The shared timer must outlive individual windows. Parenting it to
            # the first MainWindow leaves a dangling Python singleton after
            # that window is closed and another one is created.
            application = QCoreApplication.instance()
            cls._instance = SessionTimers(application or parent)
        return cls._instance

    def __init__(self, parent: QObject | None = None):
        super().__init__(parent)
        self._service: SessionClockService | None = None
        self._eit_limit_seconds = 0
        self._electrode_usage_limit_seconds = 0
        self._active_alarms = (False, False)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self.refresh)
        self._timer.start(1000)

    def values(self) -> tuple[str, str, bool, bool]:
        return self._display_values(self._snapshot())

    @property
    def active_alarms(self) -> tuple[bool, bool]:
        return self._active_alarms

    def _snapshot(self) -> SessionClockSnapshot:
        return self._service.snapshot if self._service is not None else SessionClockSnapshot()

    def _display_values(self, snapshot: SessionClockSnapshot) -> tuple[str, str, bool, bool]:
        return (
            fmt_duration(int(snapshot.eit_seconds)),
            fmt_duration(int(snapshot.electrode_system_seconds)),
            0 < self._eit_limit_seconds <= snapshot.eit_seconds,
            0 < self._electrode_usage_limit_seconds <= snapshot.electrode_system_seconds,
        )

    def bind(
        self,
        service: SessionClockService | None,
        *,
        eit_limit_minutes: int = 0,
        electrode_usage_limit_minutes: int = 0,
    ) -> None:
        self._service = service
        self.set_limits(eit_limit_minutes, electrode_usage_limit_minutes)

    def set_limits(self, eit_minutes: int, electrode_usage_minutes: int) -> None:
        self._eit_limit_seconds = eit_minutes * 60
        self._electrode_usage_limit_seconds = electrode_usage_minutes * 60
        self.refresh()

    def refresh(self):
        snapshot = self._snapshot()
        eit, es, eit_limit_reached, es_limit_reached = self._display_values(snapshot)
        self.updated.emit(eit, es, eit_limit_reached, es_limit_reached)
        active_alarms = (
            snapshot.session_active and eit_limit_reached,
            snapshot.session_active and es_limit_reached,
        )
        if active_alarms != self._active_alarms:
            self._active_alarms = active_alarms
            self.alarms_changed.emit(*active_alarms)
