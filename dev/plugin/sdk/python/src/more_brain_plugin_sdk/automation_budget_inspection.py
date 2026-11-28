"""基于真实 Runtime/预算 capability 的支持检查，不触发模型调用。"""
from typing import Protocol
from .capabilities import CapabilityKey

AUTOMATION_BUDGET_INSPECTION_SERVICE=CapabilityKey('host.service','automation-budget-inspection',1)


class AutomationBudgetInspectionV1(Protocol):
    async def inspect(self,role_id: int) -> dict: ...
