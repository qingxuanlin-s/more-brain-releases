"""自动化执行扩展契约 v1；资源与模型协议归实现插件。"""
from dataclasses import dataclass
from typing import Literal, Protocol
from .capabilities import CapabilityKey

AUTOMATION_EXECUTION_SERVICE = CapabilityKey("host.service", "automation-execution", 1)
RUNTIME_BUDGET_KIND = "runtime.budget"


class BudgetExhausted(RuntimeError):
    """Provider 在预算端口拒绝调用时报告的稳定错误。"""
    def __str__(self):
        return 'automation/budget_exhausted: ' + super().__str__()



@dataclass(frozen=True)
class BudgetSupport:
    accounting: Literal["complete", "partial", "none"]
    enforcement: Literal["preflight", "native_total", "observed"]
    covers_delegation: bool

    def __post_init__(self):
        if self.accounting not in {'complete','partial','none'} or self.enforcement not in {'preflight','native_total','observed'} or type(self.covers_delegation) is not bool:
            raise ValueError('预算支持信息不符合 v1 契约')


@dataclass(frozen=True)
class Usage:
    """input 已包含缓存，output 已包含推理；不得重复计量子项。"""
    input_tokens: int
    output_tokens: int

    def __post_init__(self):
        if any(type(v) is not int or v < 0 for v in (self.input_tokens, self.output_tokens)):
            raise ValueError("Token 用量必须为非负整数")

    @property
    def total(self) -> int:
        return self.input_tokens + self.output_tokens


class BudgetPortV1(Protocol):
    async def reserve(self, call_id: str, upper_bound: int) -> bool: ...
    async def settle(self, call_id: str, usage: Usage) -> None: ...
    async def release(self, call_id: str) -> None: ...


class RuntimeBudgetV1(Protocol):
    def describe(self) -> BudgetSupport: ...
    async def bind(self, execution_id: str, *, total_remaining: int,
                   max_output_tokens: int, port: BudgetPortV1) -> None: ...
    async def unbind(self, execution_id: str) -> None: ...


class AutomationExecutionV1(Protocol):
    async def publish(self, spec_id: str, *, expected_version: int) -> dict: ...
    async def list_revisions(self, spec_id: str) -> dict: ...
    async def list_runs(self, spec_id: str) -> dict: ...


@dataclass(frozen=True)
class AutomationRuntimeScope:
    """Host 的执行关联信息，不包含凭据或供应商协议。"""
    run_id: str
    node_id: str
    activation_attempt_id: str
    fence: int
    enforcement: Literal["strict", "observed"]
    max_output_tokens: int
    host_usage_unmetered: bool = False
    phase_id: str | None = None

AUTOMATION_CONTROL_SERVICE = CapabilityKey('host.service', 'automation-control', 1)


class AutomationControlV1(Protocol):
    async def start_run(self, spec_id: str, revision_id: str, *, request_id: str,
                        trigger_id: str | None = None) -> dict: ...
    async def get_run(self, run_id: str) -> dict:
        """返回运行快照。节点可包含 error_message，调试快照还可包含 agent_debug_log。"""
        ...
    async def cancel_run(self, run_id: str) -> dict: ...

AUTOMATION_RECOVERY_SERVICE = CapabilityKey('host.service', 'automation-recovery', 1)


class AutomationRecoveryV1(Protocol):
    async def respond(self, run_id: str, node_id: str, *, request_id: str,
                      expected_fence: int, action: Literal['approve','retry','accept_partial'],
                      text: str = '', total_limit: int | None = None,
                      node_limit: int | None = None) -> dict: ...

AUTOMATION_ARTIFACTS_SERVICE = CapabilityKey('host.service','automation-artifacts',1)
AUTOMATION_ARTIFACTS_V2_SERVICE = CapabilityKey('host.service','automation-artifacts',2)


class AutomationArtifactsV1(Protocol):
    async def list_artifacts(self,owner: dict) -> dict: ...
    async def preview(self,owner: dict,artifact_id: str,version: int|str='latest') -> dict: ...
    async def preview_input(self,run_id: str,node_id: str,snapshot_id: str) -> dict: ...


class AutomationArtifactsV2(AutomationArtifactsV1, Protocol):
    async def preview_output(self, run_id: str, node_id: str, snapshot_id: str) -> dict: ...
