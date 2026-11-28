# 插件能力清单

“支持”指当前已实现的接缝，不意味着任意旧版桌面包都具有该能力。本页基于 Host API 1.3 / Client SDK 1.6。Capability 的版本单独声明，目标桌面包和活动插件组合也要提供对应能力。入口与签名见 [接口参考](REFERENCE.md)，执行步骤见 [开发手册](GUIDE.md)。

## 1. 运行方式

| 方式 | 状态 | 适用场景 | 边界 / demo |
| --- | --- | --- | --- |
| Python 进程内 | 支持，首选 | 接口、业务服务、模型、Runtime、MCP | 同步工厂 + prepare；hello-backend |
| Python 独立进程 | 有限支持 | JSON 服务、文本接口，隔离部分故障 | v1 映射，不执行 prepare；hello-process |
| TS/TSX 浏览器 | 支持 | React 面板、导航、命令、浏览器协作 | ESM 制品 + Python 入口；hello-react |
| 只有 UI，Python 空入口 | 支持 | 没有服务端业务的 UI 扩展 | 仍须 plugin.py 和 factory |
| 无 Python 的纯 client Manifest | 尚未实现 | 未来的 client-only 插件 | 不要省略 entrypoint 或编造 runtime=none |
| TypeScript / Node 服务端 | 尚未实现 | 未来纯 TS 后端 | 无 Node runner / server SDK；不能把浏览器 SDK 当 Node SDK |
| wheel entry point | 支持 | 普通 Python 部署的包分发 | more_rag.plugins；更新后重启，不等同 ZIP 热更新 |

## 2. 后端通用能力

| 能力 | 如何实现 | Host 做什么 | 开发者负责什么 |
| --- | --- | --- | --- |
| JSON HTTP 接口 | contribute_web(method,path,handler) | 固定 Gateway、路由查找、handler lease、代际门禁 | 请求/响应 schema、输入检查、业务权限、错误码 |
| HTML 页面 | Gateway 返回 HTMLResponse，按需 contribute_ui | 控制台导航/页面入口 | HTML 转义、安全内容和 fragment 生命周期 |
| 二进制 / 自定义响应 | 进程内 handler 返回 Response | 返回 HTTP Response | Content-Type、大小、缓存、取消；process 不支持任意二进制 |
| 自定义服务 | Manifest provides + context.provide | Registry 绑定稳定 CapabilityKey | 明确方法契约、错误、主版本 |
| 插件依赖 | requires + require / optional | 强依赖校验、拓扑 prepare、Provider 变化影响消费者 | 处理可选服务缺失，不 import 插件实现 |
| 组合配置 | context.config | 按 Profile/Bundle/Row 注入 | 默认值、校验、迁移、秘密隔离 |
| 连接等资源清理 | effects.add(name,disposer) | 代际归属、逆序回收 | 获取后立即登记，避免重复关闭 |
| 异步后台工作 | spawn_task(name,awaitable) | generation 回收时取消任务 | 激活后才消费、背压、取消、可靠完成语义 |
| 后端事件订阅 | subscribe(type,handler) | 当前 Registry 定向投递、回调 lease | 事件契约、异常处理；通用 Context 没有 publish 方法 |
| 资源失效通知 | notify_resource_changed(resource_id) | 附加插件/代际身份，向 UI 推送失效 | 前端重新读取权威数据，处理断线重同步 |
| 普通静态文件 | contribute_asset + asset_url | 代际 URL 与有界历史缓存 | 内容类型、作用域、保留预期；单项当前至多 5 MiB |
| 热更新 | 工厂、prepare、health、scope/effects | 候选发布、Registry 切换、drain、lease 回收 | 无外部 import 副作用、代际资源、业务副作用补偿 |
| 安装 / 升级 / 卸载 | Manifest ZIP + 管理页/API | 制品验证、版本指针、回退、备份 | 正确制品、数据兼容与迁移说明 |

## 3. 宿主业务扩展点

Python 业务契约可从 [附带的 SDK](SDK.md#python-公共-sdk) 查阅。以下列出主要接缝及实际用途；其中 Host 私有实现路径仅供有对应源码的维护者定位。

| 接缝 | 版本化入口 / SDK 模块 | 插件可做什么 |
| --- | --- | --- |
| HTTP 就绪通知 | Host ≥1.2 · `events.HOST_HTTP_READY` | 订阅 `host.http-ready.v1`，在 HTTP 就绪后建立插件自己的连接；回调持有代际租约，插件负责重试与清理 |
| 共享 PostgreSQL | Host ≥1.1 · `host.database/postgresql/1` · `postgres` | 可信进程内插件借用事务，使用命名参数，管理专用 Schema、迁移和查询 |
| 角色引用和配置 | Host ≥1.3 · `host.service/agent-profile-references/1`、`agent.profile-settings/<plugin-id>/1` · `agent_profiles` | 角色外键、同一事务提交插件配置；保存和删除事件在提交后发出，payload 为 `{"agent_id": int}` |
| 圆桌会话与回复 | `host.service/roundtable-{sessions,interjections,recruitment,replies}/1` · `roundtable_sessions`、`roundtable_replies` | 列出快照、发消息、插话、招募、按接收端取最终结果并确认回执；投递插件提供 `roundtable.reply-destination/<plugin-id>/1` 验证目标 |
| 执行图 | `host.service/execution-graph/1`、`host.service/execution-graph-planning/1` · `execution_graph` | 读取运行拓扑和事件、暂停/恢复/取消、预演并提交派发计划 |
| SOP 自动化 | `automation*` 模块中的版本化契约 | 使用 Host 的定义、运行、修订和复核服务，贡献触发器、活动节点、数据源/动作、调度计时与投递目标 |
| 多维表与复盘 | `multitable/*`、`host.service/review-discovery/1`、`host.service/record-actions/1` · `multitable`、`review` | 通过活动 Provider 查询目录和记录、执行行操作，或消费 Host 复盘发现和记录动作；过滤使用结构化条件 |
| 技能与内置 MCP | `host.service/system-skills/1`、`host.service/skill-assets/1`、`host.service/skill-library/{1,2,3,4}`、`host.builtin-mcp/<plugin-id>/{1,2}` · `skills` | 登记包内技能、访问技能库，通过 MCP v2 提供连接配置与任务说明 |
| Runtime 配置来源 | `runtime.config-source/<id>/1`、`host.service/runtime-accounts/1` · `config_sources` | 由插件描述账号配置选择与生成原生 Runtime 配置，Host 管理稳定账号引用 |

角色编辑器组合使用 Host 1.3 和 Client SDK 1.6。后端在 Manifest 声明并提供 `agent.profile-settings/<plugin-id>/1`，实现 `AgentProfileSettingsV1.save(tx, *, agent_id, settings)`；客户端声明 `agent.profile-editor.v1` 并注册 `{ kind: "agent-profile-editor", api: 1, ... }`，用 `setSettings(value)` 提交插件草稿。Host 在当前代际调用后端，角色与插件配置同一事务保存。

其他业务接缝也有实际宿主消费者：

| 接缝 | Capability / 接口 | 能做什么 | 实现与参考 |
| --- | --- | --- | --- |
| LLM 服务商 | llm.provider/{provider-id}/1 | 新模型供应商、模型目录元信息、账号授权/文本与 agent 流 | `app/platform/llm/providers.py`、`plugins/llm-chatgpt/plugin.py`；Host `doc/49`、`doc/53` |
| Agent Runtime | runtime.adapter/{runtime-key}/2 | Agent 执行业务命令、事件、取消与运行表面 | `app/domains/research/runtime_adapters/`，`plugins/runtime-codex/plugin.py`；Host `doc/54-runtime-business-command-refactor.md` |
| Host 模型服务消费 | host.service/llm-models/1 | list_models、resolve_model、agent_stream | `app/platform/plugins/runtime/host_services.py` 的 LLMModelsService |
| MCP Provider | host.mcp/{plugin-id}/1 | 向 Agent 提供一套工具协议 ASGI app | `runtime/host_services.py` 的 PluginMcpService、`plugins/html-artifacts/plugin.py`；Host `doc/48` |
| 网页产物服务 | host.service/html-artifacts/1 | 按 run 发放产物访问授权 | HtmlArtifactsService；由可选插件提供，不能假定永远存在 |
| 圆桌输入引用 | registerComposerReferenceSource | 插入文件/外部资源引用、列举与读取引用 | 客户端 SDK composer-references；obsidian-bridge 示例 |
| 工作目录来源 | registerComposerWorkspaceSource | 插件提供当前工作目录 | 客户端 SDK composer-workspace；不是 Node 文件系统 API |
| 圆桌消息请求 | requestRoundtableMessage | 将完整 content、workingDirectory、可选 agentId 交给宿主 | 返回宿主是否接收，不代表消息执行完成 |

以上契约并不让插件通过 Registry 随意绕过业务授权。声明 `provides/requires` 表达结构依赖，不等于授予模型密钥、数据库、文件或网络权限。

当前没有独立、稳定的通用 SDK 用于注册任意检索器、embedding、reranker 或任意宿主菜单。可以在自有 Gateway / 面板实现业务，若要替换 Host 既有流程，需先找到真实消费者契约；不能编造 `register_retriever()`、`context.db`、`context.llm` 或 `context.fs`。

## 4. 浏览器 SDK 能力

| API | 用途 | 注意事项 |
| --- | --- | --- |
| context.api.request | 调用自己插件 Gateway | 自动 generation；返回 JSON，错误为 CommandError；非通用流/二进制客户端 |
| context.ui.register | 贡献 UI 元信息/React 组件 | 对应 Slot 必须声明，id 使用插件前缀；实际呈现取决于宿主挂载点 |
| context.commands.register / execute | 同页类型化命令 | 自己注册的 command 必须在 Manifest 列出；execute 需处理缺失和取消 |
| context.services.provide / get | 同页对象协作 | 浏览器运行时服务，不是后端 Capability 或跨进程代理 |
| context.events.subscribe(type,handler) | 订阅同页事件 | 返回取消函数；注册后按作用域回收 |
| context.events.subscribe(scope,handler) | 项目、圆桌、pluginResources 实时订阅 | 资源作用域须带当前 plugin ID / generation ID |
| context.events.emit | 发出客户端事件 | 不代表写入 Host 数据或广播至所有后端 |
| context.events.isConnected | 可选的连接状态读取 | 检查存在后调用；需要重新读取权威状态 |
| context.resources.read / invalidate | 资源读取缓存与失效 | key 应含插件等必要上下文；不要跨用户混用 |
| context.scope.signal / add | 活动上下文取消和清理 | 监听、timer、外部订阅登记清理；普通组件 effect 也要 cleanup |
| context.notices.show | 宿主通知浮层 | Client SDK ≥1.4；警告和错误由用户关闭 |
| context.dock.activate / close | 右侧面板开关 | 与注册的 dock contribution ID 配合 |
| context.recovery.get / set / clear | 按 contextKey/schemaVersion 恢复草稿 | 面向 UI 换代恢复，不是数据库或永久存储保证 |
| useExternalSnapshot | 订阅外部状态源 | getSnapshot 在无变化时应返回同一引用 |
| registerComposerReferenceSource | 向输入区提供引用来源 | 在宿主支持的输入表面使用，注销函数交给 scope |
| registerComposerWorkspaceSource | 提供工作目录来源 | 不直接访问系统文件 |
| requestRoundtableMessage | 请求宿主接收完整消息 | 返回是否接收；未接收时保留输入 |

## 5. UI Slot 与 contribution 对照

Slot 是 Manifest 允许请求的挂载词汇；kind 是组件注册形式，不是同一字段。当前允许的 Slot 完整列表如下：

| Manifest slots | 注册的 contribution kind | 常见用途 |
| --- | --- | --- |
| global.navigation | navigation | 主导航入口；配 viewId |
| roundtable.toolbar.v1 | navigation | 会话工具栏入口，Client SDK ≥1.5；声明页面和导航贡献的 slot |
| global.workspace | workspace | 主体页面，配同一 viewId + component |
| right-dock.tabs + right-dock.panel | dock-panel | 右侧 dock 标签与面板，需要同时声明两项 |
| global-overlay | settings-section | 设置区组件；具体呈现需宿主消费者支持 |
| execution-detail.panel | execution-detail | 回合执行明细，按 runtimes 认领，可 replace |
| roundtable.workbench | panel，slot="roundtable.workbench" | 圆桌业务面板，支持 layout/toolbar 等字段 |
| composer.input.v1 | composer-input，api: 1 | 为聚焦输入框提供同步文本替换，插件负责释放输入会话 |
| composer.preview.v1 | composer-preview，api: 1 | Client SDK ≥1.2，读取聚焦输入框正文和选区，失焦或停用时卸载 |
| agent.profile-editor.v1 | agent-profile-editor，api: 1 | Host ≥1.3 / Client SDK ≥1.6，编辑角色插件设置草稿 |

SDK 还定义 message-action（command 字段），当前注册校验没有固定 Slot 要求；不能据此承诺每个宿主界面都有消息动作呈现。自定义字符串 Slot 目前会被 Manifest 校验器拒绝；不能凭空声明新布局区域。`panel` 的 slot 也必须是宿主真正挂载且清单允许的 Slot。

Panel 接收 `context`、`visible`，可选 presentation/singleColumn；执行明细接收 ExecutionDetailProps。普通 Slot 插件不创建 React root。旧 HTMX fragment 内 React 桥接是另外一种已有接入形态，需自行管理容器及 unmount，不应与新 Slot 生命周期混用。

## 6. 明确尚未提供的能力

| 想做的事 | 当前结论 | 可行方向 |
| --- | --- | --- |
| 用纯 TS 写 Node 后端 | 未实现 | 当前先用 Python 后端 + TS 浏览器 UI |
| 不带任何 Python 文件 | Manifest 仍需 Python 入口 | 使用空 prepare 工厂 |
| 任意 shell 命令作为 Manifest launcher | 不提供 | 使用已定义的受管运行方式 |
| process 消费 requires | 拒绝激活 | 使用进程内或等待双向协议 |
| process 提供流式 LLM / Runtime / MCP ASGI | 当前 JSON 代理不能承载 | 使用进程内对应契约 |
| SDK 自动安装 Python/npm 依赖 | 不提供 | 构建阶段打包 vendor / bundle |
| 自动独立 venv / OS 沙箱 | 不提供 | 可信插件；需要时另行设计隔离 |
| 任意 HTTP 路径参数匹配 | Gateway 精确键查找 | query/body 或单一 dispatch |
| 停用自动删除业务数据 | 不会 | 卸载说明与显式数据清理流程 |
| prepare 的外部业务写入自动回滚 | 不会 | 无副作用准备、幂等、补偿或激活后执行 |
| 无限保留旧 JS chunk 和旧 Python 模块隔离 | 不保证 | 有界缓存、兼容版本、独立命名空间 |
| 把 SDK 校验通过等同上线通过 | 不成立 | 目标 Host 安装/激活/升级/卸载验收 |

## 7. 已有插件可参考的实现

以下是当前 Host 源码中的实现目录，公开开发包只提供公共 SDK 和四个通用 demo，不随包分发这些业务插件。它们说明哪些业务已经通过插件接缝实现；安装包是否附带、是否启用仍以发行版本和用户配置为准。

| 插件 ID / 源码目录 plugins/{id} | 可参考的模式 |
| --- | --- |
| llm-chatgpt | llm.provider/chatgpt/1，账号授权、凭据引用、模型流 |
| llm-jev | llm.provider/jev/1，自定义模型供应商 |
| runtime-claude | runtime.adapter/claude/2，Agent Runtime 适配 |
| runtime-codex | runtime.adapter/codex/2，Runtime 配置和 Gateway |
| runtime-codex-pty | runtime.adapter/codex-pty/2，PTY 与执行明细 React 表面 |
| runtime-simple | runtime.adapter/simple/2，进程内骨架；核心 loop 尚未实现，不应作为完整 Agent 示例 |
| html-artifacts | ASGI MCP + host.service，工具会话与资源清理 |
| local-workbench | roundtable.workbench 面板、layout/toolbar、独立实现包 |
| obsidian-bridge | 外部笔记引用、工作目录来源、完整消息发送 |
| summary-index | 后端业务页面与旧控制台 React fragment 桥接 |
| document-relations | 文档关系业务 UI 与插件接口 |
| guild-citadel | 角色设置、角色引用、会话工具栏、分厅与执行图 |
| automation-canvas | SOP 画布、执行、触发器与数据源 |
| multitable | 共享 PostgreSQL 事务和 Schema 所有权、多维表查询与数据动作 |
| skill-manager | Host 技能库、受管资产与工作台 |
| latex-suite | 文本输入贡献、预览与插件界面 |
| desktop-pet | 本地桌面 UI 与专用配置 |
| mobile-tunnel | 手机访问入口、连接资源生命周期 |
