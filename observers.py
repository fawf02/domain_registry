"""
Абстрактный базовый класс наблюдателя.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Any


# ──────────────────────────────────────────────
# Типы событий
# ──────────────────────────────────────────────
class EventType(str, Enum):
    REGISTERED   = "REGISTERED"
    DNS_UPDATED  = "DNS_UPDATED"
    DELETED      = "DELETED"


# ──────────────────────────────────────────────
# Объекты событий
# ──────────────────────────────────────────────
@dataclass
class DomainEvent:
    event_type: EventType
    domain_name: str
    owner_email: str
    extra: Any = None      

    def __str__(self) -> str:
        return (
            f"[{self.event_type.value}] domain={self.domain_name} "
            f"owner={self.owner_email}"
            + (f" extra={self.extra}" if self.extra else "")
        )


# ──────────────────────────────────────────────
# Интерфейс наблюдателя
# ──────────────────────────────────────────────
class DomainObserver(ABC):
    """Абстрактный наблюдатель. Все конкретные сервисы наследуются от него."""

    @abstractmethod
    def update(self, event: DomainEvent) -> None:
        """Получить уведомление о доменном событии."""
