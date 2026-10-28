"""In-process routine scheduler (K3, K4, U11): the same behaviour on Windows, macOS and Linux.

A routine's on/off switch is read at the moment it is due, so turning it off in Control > Routines means the
next run does not happen, and turning it on again means it does. Missed runs while the computer was off are
not replayed in a burst: the next due time is computed from now.
"""

from __future__ import annotations

import datetime as dt
import threading
from collections.abc import Callable
from dataclasses import dataclass, field


@dataclass
class Routine:
    name: str
    schedule: str  # "hourly", "every:<minutes>", "daily@HH:MM"
    action: Callable[[], object]
    enabled: Callable[[], bool] = lambda: True
    next_due: dt.datetime | None = None
    history: list[tuple[str, str]] = field(default_factory=list)  # (iso time, "ok" | error text)

    def due_after(self, now: dt.datetime) -> dt.datetime:
        if self.schedule == "hourly":
            return now.replace(minute=0, second=0, microsecond=0) + dt.timedelta(hours=1)
        if self.schedule.startswith("every:"):
            return now + dt.timedelta(minutes=int(self.schedule.split(":", 1)[1]))
        if self.schedule.startswith("daily@"):
            hh, mm = (int(x) for x in self.schedule[6:].split(":"))
            at = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
            return at if at > now else at + dt.timedelta(days=1)
        raise ValueError(f"unknown schedule {self.schedule!r}")


class Scheduler:
    def __init__(self, clock: Callable[[], dt.datetime] = dt.datetime.now, poll: float = 20.0):
        self.clock, self.poll = clock, poll
        self.routines: dict[str, Routine] = {}
        self._stop = threading.Event()
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None

    def add(self, routine: Routine) -> Routine:
        routine.next_due = routine.due_after(self.clock())
        with self._lock:
            self.routines[routine.name] = routine
        return routine

    def run_now(self, name: str) -> str:
        """'Run now' button: runs even if the routine is off (the person asked explicitly)."""
        return self._run(self.routines[name])

    def _run(self, r: Routine) -> str:
        try:
            r.action()
            result = "ok"
        except Exception as e:  # noqa: BLE001 - a failing routine is recorded, the scheduler keeps going
            result = f"error: {e}"
        r.history.append((self.clock().isoformat(timespec="seconds"), result))
        del r.history[:-50]
        return result

    def tick(self) -> list[str]:
        """Run every routine that is due and switched on now. Returns the names that ran."""
        now, ran = self.clock(), []
        with self._lock:
            due = [r for r in self.routines.values() if r.next_due and r.next_due <= now]
        for r in due:
            r.next_due = r.due_after(now)
            if r.enabled():
                self._run(r)
                ran.append(r.name)
        return ran

    def start(self) -> Scheduler:
        self._thread = threading.Thread(target=self._loop, name="routines", daemon=True)
        self._thread.start()
        return self

    def stop(self) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=self.poll + 1)

    def _loop(self) -> None:
        while not self._stop.wait(self.poll):
            self.tick()
