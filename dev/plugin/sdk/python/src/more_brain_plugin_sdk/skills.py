"""受管技能与可选内置 MCP 的公开版本化契约，不依赖宿主。"""

from dataclasses import dataclass
from typing import Any, Protocol

from .capabilities import CapabilityKey

SKILL_ASSETS_SERVICE = CapabilityKey("host.service", "skill-assets", 1)
SKILL_LIBRARY_SERVICE = CapabilityKey("host.service", "skill-library", 1)
SYSTEM_SKILLS_SERVICE = CapabilityKey("host.service", "system-skills", 1)
BUILTIN_MCP_KIND = "host.builtin-mcp"


class SystemSkillsV1(Protocol):
    """插件以自身身份登记随包公共技能，供角色按需选择。"""

    async def ensure_skill(self, *, plugin_id: str, name: str, content: str,
                           files: dict[str, str] | None = None) -> dict: ...


@dataclass(frozen=True)
class McpRunScope:
    agent_id: int
    project_id: int
    roundtable_id: int | None = None
    execution_id: int | None = None


class BuiltinMcpV1(Protocol):
    def describe(self) -> dict[str, str]: ...
    async def server_config(self, scope: McpRunScope) -> dict[str, Any]: ...


@dataclass(frozen=True)
class BuiltinMcpRunConfig:
    """同一次代际借用中生成的连接配置与任务级使用说明。"""

    server: dict[str, Any]
    instructions: str = ""


class BuiltinMcpV2(Protocol):
    def describe(self) -> dict[str, str]: ...
    async def prepare_run(self, scope: McpRunScope) -> BuiltinMcpRunConfig: ...


class SkillAssetsV1(Protocol):
    async def issue_grant(self, scope: McpRunScope) -> str: ...
    async def list_skills(self, token: str) -> dict: ...
    async def read_skill(self, token: str, skill_id: str) -> dict: ...
    async def create_skill(self, token: str, *, name: str, content: str,
                           request_id: str, scope: str = "role",
                           files: dict[str, str] | None = None) -> dict: ...
    async def update_skill(self, token: str, *, skill_id: str, base_version_id: str,
                           content: str, request_id: str, reason: str,
                           files: dict[str, str] | None = None) -> dict: ...


class SkillLibraryV1(Protocol):
    """本地控制台的只读技能目录；不签发 MCP 授权，不提供写操作。"""

    async def list_roles(self) -> dict: ...
    async def list_role_skills(self, agent_id: int) -> dict: ...
    async def read_history(self, skill_id: str, *, before: str | None = None, limit: int = 30) -> dict: ...
    async def read_version(self, skill_id: str, version_id: str) -> dict: ...


SKILL_LIBRARY_SERVICE_V2 = CapabilityKey("host.service", "skill-library", 2)


class SkillLibraryV2(SkillLibraryV1, Protocol):
    """技能目录 v2：全局列表及保留身份和版本历史的公共发布。"""

    async def list_skills(self, *, public_only: bool = False) -> dict: ...
    async def promote_public(self, skill_id: str, base_version_id: str) -> dict: ...


SKILL_LIBRARY_SERVICE_V3 = CapabilityKey("host.service", "skill-library", 3)


class SkillLibraryV3(SkillLibraryV2, Protocol):
    """技能目录 v3：多角色归属与独立复制。"""

    async def set_owners(self, skill_id: str, base_version_id: str, role_ids: list[int]) -> dict: ...
    async def copy_skill(self, skill_id: str, base_version_id: str, *, name: str,
                         role_ids: list[int], request_id: str) -> dict: ...


SKILL_LIBRARY_SERVICE_V4 = CapabilityKey("host.service", "skill-library", 4)


class SkillLibraryV4(SkillLibraryV3, Protocol):
    """技能目录 v4：本地用户删除整包及版本，原子清理 Profile 引用。"""

    async def delete_skill(self, skill_id: str, base_version_id: str) -> dict: ...
