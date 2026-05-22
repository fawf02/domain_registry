"""
Конкретные наблюдатели (Concrete Observers).
"""

import datetime
from pathlib import Path

from observers import DomainEvent, DomainObserver, EventType


# ──────────────────────────────────────────────────────────────────────────────
# WhoisService — публичная запись об изменениях
# ──────────────────────────────────────────────────────────────────────────────
class WhoisService(DomainObserver):
    """Обновляет «публичную запись» при любом изменении домена."""

    def update(self, event: DomainEvent) -> None:
        print(
            f"[WhoisService] Запись обновлена: {event}"
        )


# ──────────────────────────────────────────────────────────────────────────────
# BillingService — выставляет счёт только при регистрации
# ──────────────────────────────────────────────────────────────────────────────
class BillingService(DomainObserver):
    """
    Реагирует ТОЛЬКО на событие REGISTERED.
    (В дополнительном задании фильтрация делегирована реестру через events=['REGISTERED'],
     но сервис также умеет защититься самостоятельно.)
    """

    def update(self, event: DomainEvent) -> None:
        if event.event_type != EventType.REGISTERED:
            # Этот путь не должен достигаться при правильной подписке,
            # но оставлен как «второй рубеж».
            return
        print(
            f"[BillingService] Выставлен счёт владельцу {event.owner_email} "
            f"за регистрацию домена '{event.domain_name}'."
        )


# ──────────────────────────────────────────────────────────────────────────────
# SecurityAudit — пишет в файл audit.log
# ──────────────────────────────────────────────────────────────────────────────
class SecurityAudit(DomainObserver):
    """Записывает историю всех действий в файл audit.log."""

    LOG_FILE = Path("audit.log")

    def update(self, event: DomainEvent) -> None:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"{timestamp} | {event}\n"

        with self.LOG_FILE.open("a", encoding="utf-8") as f:
            f.write(line)

        print(f"[SecurityAudit] Запись добавлена в audit.log: {line.strip()}")


# ──────────────────────────────────────────────────────────────────────────────
# BackorderService — служба перехвата освободившихся доменов
# ──────────────────────────────────────────────────────────────────────────────
class BackorderService(DomainObserver):
    """
    Следит за удалёнными доменами.
    Если на удаляемый домен есть заявка, уведомляет претендента.
    """

    def __init__(self) -> None:
        # Имитация базы заявок: домен -> email претендента
        self._backorders: dict[str, str] = {}

    def add_backorder(self, domain_name: str, applicant_email: str) -> None:
        """Зарегистрировать заявку на домен."""
        self._backorders[domain_name] = applicant_email
        print(
            f"[BackorderService] Заявка зарегистрирована: "
            f"{applicant_email} хочет получить '{domain_name}'."
        )

    def update(self, event: DomainEvent) -> None:
        if event.event_type != EventType.DELETED:
            return
        applicant = self._backorders.get(event.domain_name)
        if applicant:
            print(
                f"[BackorderService] 🔔 Домен '{event.domain_name}' освободился! "
                f"Уведомляем претендента: {applicant}."
            )
            del self._backorders[event.domain_name]
        else:
            print(
                f"[BackorderService] Домен '{event.domain_name}' удалён, "
                f"заявок на него нет."
            )
