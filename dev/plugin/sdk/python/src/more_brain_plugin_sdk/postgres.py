"""可信进程内插件复用 Host 的 PostgreSQL 连接池；不暴露凭据或引擎所有权。"""
from contextlib import AbstractAsyncContextManager
from typing import Any, Protocol
from .capabilities import CapabilityKey

POSTGRES_POOL_V1 = CapabilityKey("host.database", "postgresql", 1)


class PostgresTransactionV1(Protocol):
    async def fetch(self, sql: str, parameters: dict[str, Any] | None = None) -> list[dict]: ...
    async def execute(self, sql: str, parameters: dict[str, Any] | None = None) -> int: ...


class PostgresPoolV1(Protocol):
    def transaction(self, *, read_only: bool = False) -> AbstractAsyncContextManager[PostgresTransactionV1]:
        """SQL 使用 :name 参数。退出提交，异常或取消回滚；仅在 context 内使用事务对象。

        插件自己管理专用 Schema 和迁移；不得更改 session 级状态或关闭共享池。
        需要以插件 generation lease 覆盖完整事务，不支持独立进程 JSON Provider。
        """
        ...
