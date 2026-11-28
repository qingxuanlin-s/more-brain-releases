"""SOP 的插件交付目标。Host 冻结产物并调度，插件负责解析和落库。"""
from typing import Protocol
from .capabilities import CapabilityKey

DELIVERY_KIND = "automation.delivery"
DELIVERY_CATALOG = CapabilityKey("host.service", "automation-delivery-catalog", 1)


class DeliveryTargetV1(Protocol):
    def describe(self) -> dict: ...
    async def destinations(self) -> list[dict]: ...
    async def deliver(self, config: dict, *, filename: str, content: bytes, request_id: str, source: dict) -> dict: ...


class DeliveryCatalogV1(Protocol):
    async def catalog(self) -> dict: ...
