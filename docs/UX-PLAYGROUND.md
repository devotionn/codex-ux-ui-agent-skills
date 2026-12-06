# 交互案例与验收边界

| 案例 | 知识 ID | 实现 | 验收 |
|---|---|---|---|
| Chat anchor | UX-021, UX-020, UX-032 | playground/app.js | 插入历史不跳动；坏例跳动；取消后无新片段 |
| Order replay | UX-031, UX-032, UX-023 | playground/server.py | 同键并发只创建一单；不同 payload 冲突；坏例重复建单 |
| Drag capture | UX-005, UX-006 | playground/app.js | 鼠标越界仍更新；键盘替代；取消清理 |

本地教学模拟。尚未覆盖图片异步高度、导航恢复、持久化幂等、真实断网与丢响应、触摸设备、手势消歧、辅助技术、动画速度连续性。浏览器脚本不等于真实设备验证。Agent 实验 Not Run；领域测试不代替隐藏 Oracle。

## Order v1.1

SQLite uses a unique operation key and a transaction; the default database is outside the served directory. UX_ORDER_DB overrides the path. Tests use temporary databases and independent SELECT queries. The client retains one operation; refresh of pending becomes unknown, and unknown blocks new operation until retry resolves it. An unchecked idempotency switch deliberately creates incorrect retries for teaching. Direct caller response discard is not real network injection; browser abort, server restart as a process, storage failure, multi-device and distributed behavior need further validation.

## Chat/drag v1.1 partial coverage

Browser tests check three sequential prepends and anchor offset tolerance of 1 CSS px in this fixture, not an industry threshold. Drag uses a local 6 CSS px movement threshold and cancels active state on pointer cancellation or unexpected capture loss; synthetic cancel in a mouse sequence is not hardware verification. Async images, navigation restoration, real streaming, nested touch scrolling, unmount and cross-browser coverage are not claimed. Pattern checks validate test markers structurally; only actual CI can establish execution.
