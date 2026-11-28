"""将指定 Host 仓库的公共 SDK 与开发中心导出到新的目录。"""

from __future__ import annotations

import argparse
from pathlib import Path
import runpy
import shutil
import subprocess
import tomllib


KIT = Path(__file__).resolve().parents[1]
PYTHON_IGNORED = shutil.ignore_patterns("__pycache__", "*.pyc")
KIT_IGNORED = shutil.ignore_patterns(
    "node_modules", "__pycache__", ".venv", "out", "dist", ".DS_Store",
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host-root", required=True, type=Path, help="More Brain Host 源码仓库根目录")
    parser.add_argument("--output", required=True, type=Path, help="尚不存在的输出目录")
    args = parser.parse_args()
    host = args.host_root.resolve()
    output = args.output.resolve()
    python_sdk = host / "sdk/python"
    python_package = python_sdk / "src/more_brain_plugin_sdk"
    client_sdk = host / "frontend/packages/plugin-sdk/src"
    if not (python_sdk / "pyproject.toml").is_file() or not (client_sdk / "index.ts").is_file():
        parser.error("--host-root 必须包含 Python 和浏览器 SDK 源码")
    if output.exists() or output.is_relative_to(KIT):
        parser.error("输出目录必须尚不存在，且不能位于开发中心内部")

    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=host, text=True).strip()
    version = tomllib.loads((python_sdk / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    versions = runpy.run_path(str(python_package / "manifest.py"))
    host_api = versions["HOST_API_VERSION"]
    client_api = versions["CLIENT_SDK_API_VERSION"]

    target = output / "dev/plugin"
    target.mkdir(parents=True)
    shutil.copy2(KIT / ".gitignore", target)
    for document in KIT.glob("*.md"):
        shutil.copy2(document, target)
    for directory in ("demos", "tools"):
        shutil.copytree(KIT / directory, target / directory, ignore=KIT_IGNORED)

    sdk_target = target / "sdk"
    python_target = sdk_target / "python"
    client_target = sdk_target / "client"
    python_target.mkdir(parents=True)
    client_target.mkdir()
    shutil.copy2(KIT / "sdk/README.md", sdk_target)
    shutil.copy2(python_sdk / "pyproject.toml", python_target)
    shutil.copytree(python_package, python_target / "src/more_brain_plugin_sdk", ignore=PYTHON_IGNORED)
    (python_target / "README.md").write_text(
        f"# More Brain Python SDK\n\n版本 {version}，要求 Python 3.11+，无第三方运行依赖。"
        "使用 `python -m pip install -e .` 安装。完整手册见 [开发中心](../../README.md)。\n",
        encoding="utf-8",
    )
    for name in ("README.md", "package.json", "package-lock.json"):
        shutil.copy2(KIT / "sdk/client" / name, client_target)
    for source in client_sdk.iterdir():
        if source.is_file() and source.suffix in {".ts", ".tsx", ".css"}:
            shutil.copy2(source, client_target)
    (target / "demos/hello-react/client/sdk.d.ts").write_text(
        'export * from "../../../sdk/client/index";\n', encoding="utf-8",
    )
    (target / "SDK-SOURCE.md").write_text(
        f"# SDK 来源\n\nHost 源码基线：`{revision}`。\n\n"
        f"Host API `{host_api}`，Client SDK API `{client_api}`，Python SDK `{version}`。\n\n"
        "文件来自指定 Host 的工作区。如果 SDK 有未提交改动，commit 无法标识完整内容。"
        "发布前请核对目标 Host、SDK 和文档中的 API 版本。\n",
        encoding="utf-8",
    )
    print(f"已导出：{target}")


if __name__ == "__main__":
    main()
