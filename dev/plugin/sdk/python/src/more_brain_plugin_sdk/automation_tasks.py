"""插件提交单步文本任务，并由既有 SOP 执行器处理。"""
from typing import Protocol

from .capabilities import CapabilityKey

AUTOMATION_TASKS_V1 = CapabilityKey("host.service", "automation-tasks", 1)
AUTOMATION_ACTIVITY_KIND = "automation.activity"


class TaskBusy(RuntimeError):
    pass


class TaskRejected(ValueError):
    pass


class AutomationTasksV1(Protocol):
    async def choices(self) -> dict: ...
    async def submit(self, *, consumer_id: str, request_id: str, operation: dict, inputs: dict) -> dict:
        """consumer_id 与 request_id 为稳定 UUID，重试须使用同样的配置与输入。

        operation.kind 为 llm 或 agent，配套提供 profile_id 或 role_id 及 instruction。
        返回运行身份 id；同一消费者有在途任务时抛出 TaskBusy。
        """
        ...
    async def cancel(self, consumer_id: str, request_id: str) -> None: ...
    async def result(self, consumer_id: str, run_id: str) -> dict:
        """status 为 running、succeeded 或 failed。成功提供 text，失败可提供 reason。"""
        ...


class AutomationActivityV1(Protocol):
    """Host 调用两个方法时均持有 Provider 的 generation lease。"""

    async def has_work(self) -> bool: ...
    async def run_one(self) -> None:
        """自行持久领取并执行一个有界活动。"""
        ...
