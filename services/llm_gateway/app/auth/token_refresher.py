from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from threading import Lock


@dataclass
class LockedTokenRefresher:
    refresh_fn: Callable[[str | None], str | None]
    _lock: Lock = field(default_factory=Lock, init=False, repr=False)

    def refresh(self, current_token: str | None) -> str | None:
        with self._lock:
            return self.refresh_fn(current_token)
