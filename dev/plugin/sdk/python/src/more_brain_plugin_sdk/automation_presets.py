"""插件可登记稳定身份的普通 SOP 草稿。"""
from typing import Protocol

from .capabilities import CapabilityKey

AUTOMATION_PRESETS_V1 = CapabilityKey("host.service", "automation-presets", 1)


class AutomationPresetsV1(Protocol):
    async def ensure_preset(self, *, spec_id: str, definition: dict) -> None:
        """只在首次登记时写入草稿，保留之后的编辑和删除。"""
        ...
