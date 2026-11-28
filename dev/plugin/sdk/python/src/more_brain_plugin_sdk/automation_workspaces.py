"""SOP 独立空间 v1；声明支持以 SOP UUID 作为产物、输入和编辑服务的范围引用。"""
from typing import Protocol, TypedDict, Literal
from .capabilities import CapabilityKey

AUTOMATION_WORKSPACES_SERVICE = CapabilityKey('host.service', 'automation-workspaces', 1)


class SopStorageReference(TypedDict):
    kind: Literal['sop']
    id: str


class AutomationWorkspacesV1(Protocol):
    async def reference(self, spec_id: str) -> dict:
        """返回以 SOP UUID 为身份的稳定存储引用。"""
        ...
