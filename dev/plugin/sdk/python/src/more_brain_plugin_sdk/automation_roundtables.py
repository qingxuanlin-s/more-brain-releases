"""圆桌委托的 Host 范围与团队检查；不授予额外资料访问权限。"""
from typing import Protocol
from .capabilities import CapabilityKey

AUTOMATION_ROUNDTABLES_SERVICE=CapabilityKey('host.service','automation-roundtables',1)


class AutomationRoundtablesV1(Protocol):
    async def inspect(self,owner: dict,roundtable_id: int) -> dict: ...
