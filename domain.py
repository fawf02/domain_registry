"""
Модель предметной области: Domain.
"""

from dataclasses import dataclass, field
from typing import List


@dataclass
class Domain:
    name:        str
    owner_email: str
    dns_servers: List[str] = field(default_factory=list)

    def __str__(self) -> str:
        dns = ", ".join(self.dns_servers) if self.dns_servers else "—"
        return f"Domain({self.name}, owner={self.owner_email}, dns=[{dns}])"
