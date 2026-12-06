# 交互案例与验收边界

| 案例 | 知识 ID | 实现 | 验收 |
|---|---|---|---|
| Chat anchor | UX-021, UX-020, UX-032 | playground/app.js | 插入历史不跳动；坏例跳动；取消后无新片段 |
| Order replay | UX-031, UX-032, UX-023 | playground/server.py | 同键并发只创建一单；不同 payload 冲突；坏例重复建单 |
| Drag capture | UX-005, UX-006 | playground/app.js | 鼠标越界仍更新；键盘替代；取消清理 |

本地教学模拟。尚未覆盖图片异步高度、导航恢复、持久化幂等、真实断网与丢响应、触摸设备、手势消歧、辅助技术、动画速度连续性。浏览器脚本不等于真实设备验证。Agent 实验 Not Run；领域测试不代替隐藏 Oracle。
