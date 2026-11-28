"""统一 Agent 执行图（Execution Graph）展示投影与流程编排控制 Host 服务契约。"""

from __future__ import annotations

from typing import Any, Literal, Protocol, Sequence, TypedDict

from .capabilities import CapabilityKey

EXECUTION_GRAPH_V1 = CapabilityKey("host.service", "execution-graph", 1)
EXECUTION_GRAPH_PLANNING_V1 = CapabilityKey("host.service", "execution-graph-planning", 1)


class ExecutionPlanPreview(TypedDict):
    preview_id: str
    session_id: int
    project_id: int
    thread_key: str
    content: str
    reason: str
    dispatches: list[dict[str, Any]]


class ExecutionGraphPlanningV1(Protocol):
    async def preview_plan(
        self,
        *,
        session_id: int,
        project_id: int,
        content: str,
        thread_key: str | None = None,
    ) -> ExecutionPlanPreview:
        """用在席角色生成并校验派发 DAG；不创建消息、Run 或回合。"""
        ...

    async def start_plan(
        self,
        *,
        session_id: int,
        project_id: int,
        preview: dict[str, Any],
    ) -> dict[str, Any]:
        """提交用户确认的草案；同一 preview_id 重试复用同一个 Run。"""
        ...


class ExecutionGraphV1(Protocol):
    async def list_session_runs(
        self,
        *,
        session_id: int,
        project_id: int | None = None,
        thread_key: str | None = None,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        """列出指定圆桌会话的执行图 Run 摘要列表。"""
        ...

    async def get_run_summary(
        self,
        *,
        run_id: int,
        project_id: int | None = None,
    ) -> dict[str, Any]:
        """获取单个执行图 Run 的状态、修订版本、预算与事件游标摘要。"""
        ...

    async def get_run_graph(
        self,
        *,
        run_id: int,
        project_id: int | None = None,
        revision: int | None = None,
    ) -> dict[str, Any]:
        """获取执行图的完整拓扑快照（Run Summary + Activation 节点 + 依赖/汇合/因果边 + 待确认计划草案）。"""
        ...

    async def list_run_events(
        self,
        *,
        run_id: int,
        project_id: int | None = None,
        after_seq: int = 0,
        limit: int = 50,
    ) -> dict[str, Any]:
        """按序号增量获取执行图持久化事件流。"""
        ...

    async def get_activation_detail(
        self,
        *,
        run_id: int,
        activation_id: int,
        project_id: int | None = None,
    ) -> dict[str, Any]:
        """获取单个激活节点的输入快照、依赖引用、验收结论与 Attempt 技术重试明细。"""
        ...

    async def control_run(
        self,
        *,
        run_id: int,
        action: Literal["pause", "resume", "cancel"],
        project_id: int | None = None,
        command_id: str | None = None,
        expected_state_version: int | None = None,
    ) -> dict[str, Any]:
        """暂停、恢复或取消整张执行图 Run。"""
        ...

    async def review_plan(
        self,
        *,
        run_id: int,
        action: Literal["approve_plan", "approve_edited_plan", "reject_plan"],
        request_id: str,
        proposal_hash: str | None = None,
        dispatches: Sequence[dict[str, Any]] | None = None,
        reason: str = "人工微调执行计划并批准",
        feedback: str = "",
        project_id: int | None = None,
    ) -> dict[str, Any]:
        """批准原计划、对派发任务与依赖边进行人工微调编排后批准（approve_edited_plan），或驳回要求重规划。"""
        ...

    async def submit_input(
        self,
        *,
        run_id: int,
        kind: Literal["answer", "continue"],
        content: str = "",
        request_id: str | None = None,
        command_id: str | None = None,
        project_id: int | None = None,
    ) -> dict[str, Any]:
        """回答等待节点的输入请求（answer）或触发下一波次继续推演（continue）。"""
        ...

    async def orchestrate_custom_plan(
        self,
        *,
        session_id: int,
        project_id: int,
        content: str,
        dispatches: Sequence[dict[str, Any]],
        thread_key: str | None = None,
        reason: str = "自定义编排多步执行计划",
    ) -> dict[str, Any]:
        """在指定圆桌会话中直接按用户编排的任务与依赖 DAG 创建并启动执行图 Run。"""
        ...
