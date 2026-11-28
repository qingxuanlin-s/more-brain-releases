# 验证记录

2026-11-29 在 macOS 核对 Host API `1.3.0`、Client SDK API `1.6.0` 和 Python SDK `1.3.0`。源码版本见 [SDK 来源](SDK-SOURCE.md)。

## 公开资料独立验证

将开发资料导出到 Host 仓库之外。在 Python 3.11.18 和 3.15.2 的独立环境安装附带的 Python SDK，确认能导入 SDK 且无法导入 Host 的 `app`。Node 为 26.13.0，npm 为 11.20.0。

从公开包的 `dev/plugin` 执行：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e sdk/python
npm --prefix sdk/client ci --ignore-scripts --no-audit --no-fund
npm --prefix demos/hello-react/client ci --ignore-scripts --no-audit --no-fund
npm --prefix demos/hello-react/client run typecheck
npm --prefix demos/hello-react/client run build
.venv/bin/python tools/check.py --require-client
for demo in demos/*; do
  .venv/bin/python tools/pack.py "$demo" || exit
done
(cd out && shasum -a 256 -c *.sha256)
```

React 类型检查和构建通过。四个 demo 的清单、工厂及冒烟检查通过，生成的四份 ZIP 校验和均匹配。hello-process 的冒烟检查覆盖映射和本地方法调用。

## 源码 Host 离线验证

- Python SDK 及 SDK/Host 集成测试共 16 项通过。
- 四份 ZIP 均通过真实 Host 的 `stage_plugin_archive`，安装路径重定向至临时目录。React 清单解析为移动端可见，页面挂载点为 `roundtable.toolbar.v1`。
- React 清单、制品与代际测试中，9 项通过。另有一项因 Host 工作区发现不到所需的 `example-inspector` fixture 而报错。

实际桌面安装、页面渲染、通知显示、冻结版 process launcher 及跨发行版热更新仍需在目标桌面版本上验收。
