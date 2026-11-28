"""多段运行身份的 Host 支持声明；编排与分配由 Host 拥有。"""
from typing import Protocol
from .capabilities import CapabilityKey

AUTOMATION_PHASES_SERVICE=CapabilityKey('host.service','automation-runtime-phases',1)


class AutomationRuntimePhasesV1(Protocol):
    async def list_phases(self,run_id: str,node_id: str) -> dict: ...
