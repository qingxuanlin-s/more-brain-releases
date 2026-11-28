"""质检反馈返工 v1；有界重放任务链，共享原节点与运行预算。"""
from typing import Protocol
from .capabilities import CapabilityKey

AUTOMATION_REWORK_SERVICE = CapabilityKey('host.service', 'automation-rework', 1)


class AutomationReworkV1(Protocol):
    async def describe(self) -> dict:
        """返回 max_iterations、task_kinds、shared_budget、auto_group；不启动任务。"""
        ...
