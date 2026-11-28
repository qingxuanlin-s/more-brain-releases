"""节点调试契约：v1 使用发布版本；v2 使用独立草稿快照。"""
from typing import Protocol
from .capabilities import CapabilityKey

AUTOMATION_DEBUG_SERVICE = CapabilityKey('host.service', 'automation-debug', 1)


class AutomationDebugV1(Protocol):
    async def start_debug(self, spec_id: str, revision_id: str, node_id: str, *, request_id: str) -> dict:
        """真实执行上游依赖及目标；未包含的异常分支按停止处理。"""
        ...


AUTOMATION_DRAFT_DEBUG_SERVICE = CapabilityKey('host.service', 'automation-debug', 2)


class AutomationDebugV2(AutomationDebugV1, Protocol):
    async def start_draft_debug(self, spec_id: str, expected_version: int, node_id: str, *, request_id: str) -> dict:
        """冻结指定草稿版本，只校验并执行目标及上游；不发布或启用触发源。"""
        ...
