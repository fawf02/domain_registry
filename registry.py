"""
Субъект (Subject) — реестр доменов.
"""

from typing import Dict, List, Optional, Set

from domain import Domain
from observers import DomainEvent, DomainObserver, EventType


class DomainRegistry:
    """
    «Источник истины» для доменных имён.
    Реализует паттерн Observer (Subject).
    """

    def __init__(self) -> None:
        self._domains:   Dict[str, Domain] = {}
        # observer -> множество интересующих его типов событий (None = все)
        self._observers: Dict[DomainObserver, Optional[Set[EventType]]] = {}

    # ── Управление подпиской ──────────────────────────────────────────────

    def subscribe(
        self,
        observer: DomainObserver,
        events: Optional[List[str]] = None,
    ) -> None:
        """
        Подписать наблюдателя.

        :param observer: экземпляр DomainObserver
        :param events:   список строк-событий, напр. ['REGISTERED', 'DELETED'].
                         None (или не передавать) — подписка на все события.
        """
        filter_set: Optional[Set[EventType]] = None
        if events is not None:
            filter_set = {EventType(e) for e in events}
        self._observers[observer] = filter_set

    def unsubscribe(self, observer: DomainObserver) -> None:
        self._observers.pop(observer, None)

    # ── Внутренние методы ─────────────────────────────────────────────────

    def _notify(self, event: DomainEvent) -> None:
        """Уведомить всех подходящих наблюдателей. Падение одного не ломает цепочку."""
        for observer, allowed in self._observers.items():
            if allowed is not None and event.event_type not in allowed:
                continue          # наблюдатель не интересуется этим событием
            try:
                observer.update(event)
            except Exception as exc:                          # обработка исключений
                print(
                    f"[Registry] WARN: наблюдатель {observer.__class__.__name__} "
                    f"упал с ошибкой: {exc}. Продолжаем уведомление."
                )

    # ── Доменные операции ─────────────────────────────────────────────────

    def register(self, domain: Domain) -> None:
        if domain.name in self._domains:
            raise ValueError(f"Домен '{domain.name}' уже зарегистрирован.")
        self._domains[domain.name] = domain
        self._notify(DomainEvent(
            event_type=EventType.REGISTERED,
            domain_name=domain.name,
            owner_email=domain.owner_email,
            extra={"dns": domain.dns_servers},
        ))

    def update_dns(self, name: str, new_dns: List[str]) -> None:
        if name not in self._domains:
            raise KeyError(f"Домен '{name}' не найден в реестре.")
        self._domains[name].dns_servers = new_dns
        self._notify(DomainEvent(
            event_type=EventType.DNS_UPDATED,
            domain_name=name,
            owner_email=self._domains[name].owner_email,
            extra={"new_dns": new_dns},
        ))

    def delete(self, name: str) -> None:
        if name not in self._domains:
            raise KeyError(f"Домен '{name}' не найден в реестре.")
        domain = self._domains.pop(name)
        self._notify(DomainEvent(
            event_type=EventType.DELETED,
            domain_name=name,
            owner_email=domain.owner_email,
        ))

    def get(self, name: str) -> Optional[Domain]:
        return self._domains.get(name)
