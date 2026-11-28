"""自动化扩展节点 v1；模型目录不暴露端点凭据，计时协议由插件拥有。"""
from typing import Protocol
from .capabilities import CapabilityKey

AUTOMATION_NODES_SERVICE = CapabilityKey("host.service", "automation-nodes", 1)
TIMING_KIND = "automation.timing"


class AutomationNodesV1(Protocol):
    async def models(self) -> dict: ...


class TimingProviderV1(Protocol):
    def configure(self, timing: dict) -> dict: ...
    def release_at(self, config: dict, occurred_at: str) -> str | None:
        """返回带时区的放行时刻；None 表示仅手动处理。"""
        ...
