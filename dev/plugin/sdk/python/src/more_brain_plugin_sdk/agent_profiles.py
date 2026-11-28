"""角色配置扩展与宿主拥有的稳定角色引用（Host API 1.3）。"""

from typing import Protocol

from .capabilities import CapabilityKey
from .postgres import PostgresTransactionV1

AGENT_PROFILE_REFERENCES_V1 = CapabilityKey("host.service", "agent-profile-references", 1)
AGENT_PROFILE_DELETED_V1 = "host.agent-profile.deleted.v1"
AGENT_PROFILE_SAVED_V1 = "host.agent-profile.saved.v1"
# 两个事件均在角色事务提交后发布，payload 为 {"agent_id": int}。


def agent_profile_settings_key(plugin_id: str) -> CapabilityKey:
    return CapabilityKey("agent.profile-settings", plugin_id, 1)


class AgentProfileReferencesV1(Protocol):
    @property
    def postgres_foreign_key_target(self) -> str:
        """仅用于插件表的 REFERENCES 子句，不授予对宿主表的查询契约。"""
        ...

    async def lock_existing(self, transaction: PostgresTransactionV1, agent_ids: list[int]) -> list[int]:
        """在同一事务内锁住仍存在的角色引用，防止并发删除。"""
        ...


class AgentProfileSettingsV1(Protocol):
    async def save(self, transaction: PostgresTransactionV1, *, agent_id: int, settings: object) -> None:
        """验证并保存插件配置。事务与角色资料一同提交，插件只访问自己的表。"""
        ...
