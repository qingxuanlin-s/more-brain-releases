"""运行时派生插件的配置源协议；敏感材料仅供后端消费。"""

from dataclasses import dataclass, field
from typing import Any, Protocol
from .capabilities import CapabilityKey


RUNTIME_ACCOUNT_HOST_FEATURE = CapabilityKey("host.service", "runtime-accounts", 1)


@dataclass(frozen=True)
class RuntimeConfigChoice:
    id: str
    name: str
    available: bool = True
    reason: str = ""


@dataclass(frozen=True)
class RuntimeSourceConfig:
    source: str
    config_id: str
    revision: str
    # 避免异常日志或调试 repr 意外打印密钥。
    config: dict[str, Any] = field(repr=False)


class RuntimeConfigSource(Protocol):
    """targets 为已有 runtime.adapter 的 key；不注册新运行时。"""

    targets: tuple[str, ...]
    label: str

    async def list_configs(self, runtime: str) -> list[RuntimeConfigChoice]: ...
    async def resolve(self, runtime: str, config_id: str) -> RuntimeSourceConfig: ...
