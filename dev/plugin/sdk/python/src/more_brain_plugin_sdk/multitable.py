"""多维表格 v1：存储由 Provider 插件拥有，Host 不接触其数据库。

可信插件消费者须通过 acquire_capability 持有覆盖完整 await 的 generation lease。
本地单用户工作区协议；不是远程多租户身份或授权协议。过滤器是结构化 AST，不接受 SQL。
"""
from typing import Protocol
from .capabilities import CapabilityKey

MULTITABLE_CATALOG_V1 = CapabilityKey("multitable", "catalog", 1)
MULTITABLE_ENSURE_TABLE_V1 = CapabilityKey("multitable", "ensure-table", 1)
MULTITABLE_RECORDS_V1 = CapabilityKey("multitable", "records", 1)
MULTITABLE_QUERY_V1 = CapabilityKey("multitable", "query", 1)
MULTITABLE_DATA_PROVIDER = "multitable"


class MultitableCatalogV1(Protocol):
    async def catalog(self) -> dict:
        """列保留其查询类型。formula 非空表示值由表格计算，只读。"""
        ...
    async def create_table(self, name: str, fields: list[dict]) -> dict: ...
    async def update_table(self, table_id: str, *, name: str, fields: list[dict], expected_revision: int) -> dict: ...
    async def save_view(self, table_id: str, *, name: str, query: dict, view_id: str | None = None,
                        expected_revision: int | None = None) -> dict: ...


class MultitableEnsureTableV1(Protocol):
    async def ensure_table(self, table_id: str, *, name: str, fields: list[dict]) -> dict:
        """按稳定 UUID 幂等建表或补充字段，保留现有字段定义与记录。返回实际表结构。"""
        ...


class MultitableRecordsV1(Protocol):
    async def write_record(self, table_id: str, *, data: dict, record_id: str | None = None,
                           expected_revision: int | None = None) -> dict:
        """公式列由表格从同一行重算，传入的公式列值会被忽略。"""
        ...
    async def delete_record(self, table_id: str, record_id: str, *, expected_revision: int) -> dict: ...
    async def ingest(self, table_id: str, *, request_id: str, records: list[dict], source: dict) -> dict:
        """records 为 {external_key, data}；重试使用同 request_id，同键合并不覆盖人工改过的字段。"""
        ...


class MultitableQueryV1(Protocol):
    async def query(self, table_id: str, query: dict) -> dict:
        """完整范围在 PG 筛选和聚合；仅明细分页，不用当前页计算统计。"""
        ...


MULTITABLE_KEYED_WRITE_V1 = CapabilityKey("multitable", "keyed-write", 1)


class MultitableKeyedWriteV1(Protocol):
    async def tracked_records(self, table_id: str, *, namespace: str, after: str | None,
                              limit: int) -> list[dict]: ...

    async def overwrite_by_key(self, table_id: str, *, key_field: str, request_id: str,
                               records: list[dict], source: dict) -> dict:
        """匹配目标字段，保留人工保护字段。记录可带 update_only=true 仅更新已存在行。"""
        ...


MULTITABLE_ROW_ACTIONS_V1 = CapabilityKey("multitable", "row-actions", 1)


class MultitableRowActionsV1(Protocol):
    async def run_pending_actions(self, table_id: str, *, namespace: str,
                                  field_id: str, limit: int) -> dict:
        """仅执行本来源已持久化且仍待处理的记录。"""
        ...


MULTITABLE_REVIEW_PRESET_V1 = CapabilityKey("multitable", "review-preset", 1)


class MultitableReviewPresetV1(Protocol):
    async def ensure_review_table(self) -> dict:
        """配置复盘台账，返回 table_id、key_field、action_field 和来源字段映射。"""
        ...


MULTITABLE_ROW_ACTIONS_V2 = CapabilityKey("multitable", "row-actions", 2)


class MultitableRowActionsV2(Protocol):
    async def run_pending_actions(self, table_id: str, *, namespace: str,
                                  field_id: str, limit: int, skip_if: dict[str, str] | None = None) -> dict:
        """可按字段等值跳过已由来源关闭的记录。"""
        ...
