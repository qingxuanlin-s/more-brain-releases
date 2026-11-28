"""SOP 原生问答续接：问题身份、累计预算与原执行历史保持关联。"""
from typing import Protocol
from .capabilities import CapabilityKey

AUTOMATION_INPUTS_SERVICE=CapabilityKey('host.service','automation-inputs',1)


class AutomationInputsV1(Protocol):
    async def pending(self,run_id: str,node_id: str) -> dict: ...
    async def answer(self,run_id: str,node_id: str,*,input_id: int,request_id: str,expected_fence: int,
                     option_id: str='',text_value: str='',phase_tokens: int|None=None,
                     total_limit: int|None=None,node_limit: int|None=None) -> dict: ...
