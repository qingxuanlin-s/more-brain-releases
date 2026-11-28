# React + Python 完整示例

本插件展示会话工具栏入口、按需加载的 workspace、宿主通知、客户端命令、Gateway、取消请求和恢复草稿。要求 Client SDK 1.5 或更高。宿主负责 React root，插件只提供组件。无独立端口、无开发服务器、无 npm 运行时安装。

从本目录开始：

```bash
cd client
npm ci
npm run typecheck
npm run build
cd ..
python -m more_brain_plugin_sdk validate .
python ../../tools/pack.py .
```

Python 需为已安装 SDK 的环境。构建输出 `dist/client.js`；`styles=[]` 因为 demo 没有 CSS 文件。如果增加 CSS import，需固定 CSS 输出名并将相应文件加入 `client.styles`。保留完整 dist，包括动态导入 chunks。

先在公开包的 `sdk/client` 目录运行 `npm ci`，为 SDK 源码安装 React 类型。demo 的 `client/sdk.d.ts` 指向 `../../../sdk/client/index`。复制 demo 到其他路径时，将它改为本机 SDK 的实际相对路径。

打包、导入并启用后，在会话工具栏打开「React 开发示例」。输入文字应显示 echo 和 generation，点击「发送通知」可看到宿主通知。切换页面或卸载会取消请求；输入草稿用于同一浏览器运行期间换代恢复，不承诺永久持久化。遇到代际 409 时 Host 会同步插件描述，不应自动重放写入请求。

锁定的依赖版本用于此 demo，与当前宿主 React 19 匹配；生成的 lockfile 应随自己的插件项目提交。React / react-dom / SDK 保持 external，不能复制另一套 React。宿主源码的插件 Vite 配置有 ID 白名单，本示例独立构建，不需要修改白名单。
