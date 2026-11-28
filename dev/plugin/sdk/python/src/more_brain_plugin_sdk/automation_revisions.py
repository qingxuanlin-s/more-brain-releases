"""显式应用已冻结的独立修订成果；保留冲突与未知写回事实。"""
from typing import Protocol
from .capabilities import CapabilityKey

AUTOMATION_REVISIONS_SERVICE=CapabilityKey('host.service','automation-revisions',1)


class AutomationRevisionsV1(Protocol):
    async def apply(self,run_id: str,node_id: str,snapshot_id: str,*,request_id: str) -> dict: ...
