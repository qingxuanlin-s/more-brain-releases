"""本地输入路径 v2：只提交文件名和完整路径，不上传源文件内容。"""
from typing import Protocol
from .capabilities import CapabilityKey

AUTOMATION_INPUT_PATHS_SERVICE = CapabilityKey('host.service', 'automation-input-files', 2)
AUTOMATION_FILE_NODES_SERVICE = CapabilityKey('host.service', 'automation-file-nodes', 1)

class AutomationFileNodesV1(Protocol):
    def file_node_contract(self) -> dict:
        """声明 file 节点为固定版本的数据源；任务仍须从触发入口可达。"""
        ...

class AutomationInputPathsV2(Protocol):
    async def select_paths(self, kind: str) -> dict:
        """系统选择器返回 paths（name/path/is_directory）；取消返回空列表，不读取文件内容。"""
        ...

    async def register_paths(self, owner: dict, paths: list[dict]) -> dict:
        """只持久化名称与绝对路径清单，返回固定版本的元数据引用，不复制源文件。"""
        ...
