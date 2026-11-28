"""人工核对未知文件副作用，不允许据此盲重放写回。"""
from typing import Protocol
from .capabilities import CapabilityKey

AUTOMATION_REVISION_REVIEW_SERVICE=CapabilityKey('host.service','automation-revision-review',1)


class AutomationRevisionReviewV1(Protocol):
    async def inspect(self,receipt_id: str) -> dict: ...
    async def reconcile(self,receipt_id: str,*,request_id: str,expected_content_hash: str,note: str) -> dict: ...
