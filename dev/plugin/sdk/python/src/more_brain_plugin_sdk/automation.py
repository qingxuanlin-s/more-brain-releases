"""SOP 自动化公开服务 v1；插件不依赖 Host 内部模块。"""
from typing import Protocol
from .capabilities import CapabilityKey

AUTOMATION_SERVICE = CapabilityKey("host.service", "automation", 1)
AUTOMATION_V2_SERVICE = CapabilityKey("host.service", "automation", 2)
AUTOMATION_DELETION_SERVICE = CapabilityKey("host.service", "automation-deletion", 1)


class AutomationConflict(ValueError):
    """草稿版本已变化，需要刷新后重新编辑。"""


class AutomationServiceV1(Protocol):
    async def list_specs(self) -> dict: ...
    async def get_spec(self, spec_id: str) -> dict: ...
    async def save_spec(self, definition: dict, *, spec_id: str | None,
                        expected_version: int | None, request_id: str | None = None) -> dict: ...
    async def validate_definition(self, definition: dict) -> dict: ...
    async def catalog(self) -> dict: ...


class AutomationServiceV2(AutomationServiceV1, Protocol):
    """草稿支持自动计量、默认模型输出上限和统一异常动作。

    budget.enforcement 可为 auto，max_output_tokens 可为 null。
    error_policy.on_exception 可为 human、skip 或 stop，优先于已有的两条异常策略。
    """


class AutomationDeletionServiceV1(Protocol):
    async def delete_spec(self, spec_id: str, *, expected_version: int) -> dict: ...
