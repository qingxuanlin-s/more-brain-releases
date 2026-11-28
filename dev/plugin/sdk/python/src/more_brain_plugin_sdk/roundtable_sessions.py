"""圆桌会话分厅总览、状态快照与会话配置 Host 服务契约。"""

from __future__ import annotations

from typing import Any, Protocol, Sequence, TypedDict

from .capabilities import CapabilityKey

ROUNDTABLE_SESSIONS_V1 = CapabilityKey("host.service", "roundtable-sessions", 1)
ROUNDTABLE_INTERJECTIONS_V1 = CapabilityKey("host.service", "roundtable-interjections", 1)
ROUNDTABLE_RECRUITMENT_V1 = CapabilityKey("host.service", "roundtable-recruitment", 1)


class RoundtableRecruitmentCandidate(TypedDict):
    id: int
    name: str
    runtime: str
    character: str


class RoundtableRecruitmentV1(Protocol):
    async def list_recruitment_candidates(
        self, *, session_id: int, project_id: int,
    ) -> list[RoundtableRecruitmentCandidate]:
        """返回指定会话尚未入席的已启用角色。"""
        ...

    async def recruit_participants(
        self, *, session_id: int, project_id: int, agent_ids: Sequence[int],
    ) -> None:
        """把已启用角色追加到指定会话。重复追加同一角色是幂等操作。"""
        ...


class RoundtableInterjectionsV1(Protocol):
    async def steer_turn(
        self,
        *,
        session_id: int,
        project_id: int,
        thread_key: str,
        turn_id: int,
        content: str,
        snapshot_text: str = "",
        snapshot_kind: str = "reply",
    ) -> None:
        """向指定 Thread 的运行中回合提交插话，使用 Runtime 的现有回执与消息落库。"""
        ...


class RoundtableSessionsV1(Protocol):
    async def list_session_snapshots(
        self,
        *,
        project_id: int | None = None,
        limit: int = 24,
        turn_limit: int = 36,
        trace_limit: int = 120,
        message_limit: int = 20,
    ) -> dict[str, Any]:
        """返回分厅快照及活跃专题/圆桌上下文。

        回合可包含 ``supports_steering``，用户插话消息可包含 ``interjection`` 及投递回执。
        """
        ...

    async def enqueue_message(
        self,
        *,
        session_id: int,
        project_id: int,
        content: str,
        thread_key: str | None = None,
    ) -> dict[str, Any]:
        """向指定圆桌分厅发送用户指令并触发回合或执行图 Run。"""
        ...

    async def stop_turn(
        self,
        *,
        session_id: int,
        turn_id: int,
        project_id: int | None = None,
    ) -> dict[str, Any]:
        """停止指定圆桌分厅中正在执行的单个回合。"""
        ...

    async def update_execution_mode(
        self,
        *,
        session_id: int,
        project_id: int,
        execution_template: str | None = None,
        speech_mode: str = "manual",
        plan_review: str | None = None,
        history_policy: str | None = None,
    ) -> dict[str, Any]:
        """切换圆桌分厅的协作编排模板（manual / supervisor / chorus）与计划确认/记忆隔离策略。"""
        ...

    async def update_participants(
        self,
        *,
        session_id: int,
        project_id: int,
        agent_ids: Sequence[int],
        leader_agent_id: int | None = None,
    ) -> dict[str, Any]:
        """更新圆桌分厅的在席 Agent 名单及可选的主理人角色。"""
        ...
