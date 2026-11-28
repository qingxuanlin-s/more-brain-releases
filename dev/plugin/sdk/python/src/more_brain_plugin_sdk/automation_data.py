"""供 SOP 发现和读取结构化数据源的公开协议。"""
from dataclasses import dataclass
from typing import Protocol

from .capabilities import CapabilityKey

DATA_SOURCE_KIND = "automation.data-source"
DATA_ACTION_KIND = "automation.data-action"
DATA_RECONCILIATION_KIND = "automation.data-reconciliation"
DATA_PENDING_ACTION_KIND = "automation.data-pending-action"
AUTOMATION_DATA_V1 = CapabilityKey("host.service", "automation-data", 1)


@dataclass(frozen=True)
class DatasetRows:
    rows: list[dict]
    references: list[dict]


@dataclass(frozen=True)
class ReconciledDatasetRows:
    rows: list[dict]
    scope: dict
    identity_fields: tuple[str, ...]
    closed_value: str


class DataSourceV1(Protocol):
    async def list_datasets(self) -> list[dict]:
        """返回数据集 id、name、fields 和可选 source_name。字段声明 id、name、type 和 operators。"""
        ...

    async def read_rows(self, dataset_id: str, *, conditions: list[dict], sorts: list[dict],
                        limit: int, offset: int) -> list[dict] | DatasetRows | ReconciledDatasetRows:
        """先校验和筛选，再排序和分页。返回按字段 ID 组织的 JSON 记录。"""
        ...


class AutomationDataV1(Protocol):
    async def catalog(self) -> dict: ...


class DataActionV1(Protocol):
    async def list_targets(self) -> list[dict]: ...
    async def execute(self, dataset_id: str, action_id: str, *, references: list[dict]) -> dict:
        """按冻结的记录引用执行。返回 completed、failed 和逐项结果。"""
        ...


class DataReconciliationV1(Protocol):
    async def reconcile(self, dataset_id: str, *, scope: dict, rows: list[dict], preserve_actions: bool) -> list[dict]:
        """只返回应更新的既有稳定键和来源状态，调用方禁止插入这些更新。"""
        ...


class DataPendingActionV1(Protocol):
    async def execute_pending(self, dataset_id: str, action_id: str, *, namespace: str,
                              limit: int, skip_if: dict) -> dict: ...
