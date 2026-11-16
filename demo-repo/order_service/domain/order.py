from dataclasses import dataclass


@dataclass
class Order:
    total: int
    status: str = "draft"
