"""触发源协议：Provider 拥有外部协议，Host 拥有游标、投递与运行。"""
from dataclasses import dataclass,field
from typing import Protocol
from .capabilities import CapabilityKey

TRIGGER_KIND='automation.trigger'
AUTOMATION_SOURCES_SERVICE=CapabilityKey('host.service','automation-sources',1)
AUTOMATION_SOURCES_V2_SERVICE=CapabilityKey('host.service','automation-sources',2)


@dataclass(frozen=True)
class TriggerEvent:
    id: str
    occurred_at: str
    payload: dict=field(default_factory=dict)
    input_snapshot_ids: tuple[str,...]=()
    # 逐次投递的结构化事件可携带 provider、dataset_id 和已冻结的行引用。
    selection: dict | None = None


@dataclass(frozen=True)
class TriggerPoll:
    cursor: dict
    events: tuple[TriggerEvent,...]=()


class TriggerDataPortV1(Protocol):
    async def artifact(self,artifact_id: str) -> dict: ...
    async def messages(self,roundtable_id: int) -> list[dict]: ...


class TriggerProviderV1(Protocol):
    def describe(self) -> dict: ...
    def configure(self,trigger: dict) -> dict: ...
    async def poll(self,config: dict,cursor: dict,observed_at: str,port: TriggerDataPortV1) -> TriggerPoll: ...


class TriggerProviderV2(Protocol):
    """describe.requires_event 要求真实事件；accepts_sop_dispatch 声明可接收 SOP 节点唤醒。
    Host 根据此能力发现接收入口，冻结目标版本、输入与因果链后持久投递。
    """
    def describe(self) -> dict: ...
    def configure(self, trigger: dict) -> dict: ...
    async def poll(self, config: dict, cursor: dict, observed_at: str, port: TriggerDataPortV1) -> TriggerPoll: ...


class AutomationSourcesV1(Protocol):
    async def catalog(self) -> dict: ...
    async def set_enabled(self,spec_id: str,revision_id: str,enabled: bool) -> dict: ...
    async def status(self,spec_id: str) -> dict: ...


class AutomationSourcesV2(AutomationSourcesV1, Protocol):
    """Host 支持 kind=sop 的唤醒节点；目录返回同课题已发布的目标稳定引用。"""
    async def sop_catalog(self, owner: dict, spec_id: str | None = None) -> dict: ...
