"""复盘发现与记录动作的公开契约。"""
from typing import Protocol

from .capabilities import CapabilityKey
from .automation_data import DATA_RECONCILIATION_KIND, DATA_SOURCE_KIND

REVIEW_DISCOVERY_V1 = CapabilityKey("host.service", "review-discovery", 1)
RECORD_ACTIONS_V1 = CapabilityKey("host.service", "record-actions", 1)
REVIEW_QUERY_V1 = CapabilityKey("host.service", "review-query", 1)
REVIEW_DATA_SOURCE_V1 = CapabilityKey(DATA_SOURCE_KIND, "review", 1)
REVIEW_DATA_RECONCILIATION_V1 = CapabilityKey(DATA_RECONCILIATION_KIND, REVIEW_DATA_SOURCE_V1.name, 1)


class ReviewDiscoveryV1(Protocol):
    async def discover(self, *, kind: str, group_id: int, limit: int) -> list[dict]: ...
    async def answered_questions(self, *, group_id: int, question_ids: list[int]) -> list[dict]: ...


class RecordActionsV1(Protocol):
    def catalog(self) -> list[dict]: ...
    async def invoke(self, action: str, *, inputs: dict) -> None: ...


REVIEW_MEMORY_RECONCILIATION_V1 = CapabilityKey("host.service", "review-memory-reconciliation", 1)


class ReviewMemoryReconciliationV1(Protocol):
    async def resolved_memories(self, *, group_id: int, observations: list[dict],
                                preserve_receipts: bool) -> list[dict]: ...
