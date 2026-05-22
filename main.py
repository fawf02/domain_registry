"""
Тестовый сценарий.
"""

from domain import Domain
from registry import DomainRegistry
from services import BackorderService, BillingService, SecurityAudit, WhoisService


def separator(title: str) -> None:
    print(f"\n{'─' * 55}")
    print(f"  {title}")
    print(f"{'─' * 55}")


if __name__ == "__main__":

    # ── 1. Создаём реестр ────────────────────────────────────────────────
    registry = DomainRegistry()

    # ── 2. Создаём сервисы ───────────────────────────────────────────────
    whois   = WhoisService()
    billing = BillingService()
    audit   = SecurityAudit()
    backorder = BackorderService()

    # ── 3. Подписываем наблюдателей ──────────────────────────────────────

    registry.subscribe(whois)
    registry.subscribe(billing, events=["REGISTERED"])   # ← фильтрация по типу
    registry.subscribe(audit)
    registry.subscribe(backorder, events=["DELETED"])    # интересует только удаление

    # ── 4. Заявка на домен до его регистрации ────────────────────────────
    backorder.add_backorder("google.kz", "pretender@mail.kz")

    # ════════════════════════════════════════════════════════════════
    # Сценарий А: Регистрация домена
    # Ожидается: Billing ✓, Whois ✓, Audit ✓, BackorderService — нет
    # ════════════════════════════════════════════════════════════════
    separator("Сценарий А: Регистрация google.kz")

    google = Domain(
        name="google.kz",
        owner_email="admin@google.kz",
        dns_servers=["nic1.google.com", "nic2.google.com"],
    )
    registry.register(google)

    # ════════════════════════════════════════════════════════════════
    # Сценарий Б: Смена DNS
    # Ожидается: Whois ✓, Audit ✓; Billing — игнорирует
    # ════════════════════════════════════════════════════════════════
    separator("Сценарий Б: Смена DNS для google.kz")

    registry.update_dns("google.kz", ["nic3.google.com", "nic4.google.com"])

    # ════════════════════════════════════════════════════════════════
    # Сценарий В: Удаление домена
    # Ожидается: BackorderService ✓, Whois ✓, Audit ✓; Billing — нет
    # ════════════════════════════════════════════════════════════════
    separator("Сценарий В: Удаление google.kz")

    registry.delete("google.kz")

    # ════════════════════════════════════════════════════════════════
    # Сценарий Г: Проверка устойчивости (упавший наблюдатель)
    # ══════════════════════════════════════
    def update(self, event):
            raise RuntimeError("Я сломан!")

    # Регистрируем «сломанный» сервис
    from observers import DomainObserver  # noqa: E402

    class BrokenService(DomainObserver):
        def update(self, event):
            raise RuntimeError("Сервис недоступен!")

    broken = BrokenService()
    registry.subscribe(broken)

    example = Domain("example.kz", "owner@example.kz", ["ns1.example.kz"])
    registry.register(example)   # Broken упадёт, но остальные продолжат

    print("\n✅ Тестовый сценарий завершён. Лог сохранён в audit.log")
