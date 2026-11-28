"""圆桌结果通知协议。Host 持久保存回执，插件验证接收端并投递。"""

from dataclasses import dataclass
from typing import Protocol

from .capabilities import CapabilityKey

REPLY_DESTINATION_KIND = "roundtable.reply-destination"
ROUNDTABLE_REPLIES_V1 = CapabilityKey("host.service", "roundtable-replies", 1)
REPLY_ROUTE_COOKIE = "more_brain_reply_route"


class ReplyDestinationV1(Protocol):
    def resolve_reply_target(self, proof: str, host: str) -> str | None: ...


@dataclass(frozen=True, slots=True)
class RoundtableReply:
    id: str
    title: str
    body: str


class RoundtableRepliesV1(Protocol):
    async def pending(self, provider: str, target: str, *, limit: int) -> list[RoundtableReply]: ...
    async def acknowledge(self, provider: str, target: str, ids: list[str]) -> None: ...
