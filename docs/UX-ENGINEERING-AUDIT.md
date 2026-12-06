# UI/UX 工程增量审计

Baseline: aaf151655cd53e017c5493630b11e9bd5201795d。源码与 Git 历史检查，不是运行验证。
既有开放 PR #1 独立处理，不改变其分支。

| Capability | 基线状态 | Evidence | Decision | Priority |
|---|---|---|---|---|
| Codex routing | 文档实现 | AGENTS.md, .agents/rules | 保留，增量检索入口 | P0 |
| Skills | 10 个流程文档 | .agents/skills/README.md | 复用，不新增 70 个 Skill | P0 |
| Tokens / components | 尚未导入 | docs/PHASE-2-PLAN.md | 独立上游移植，不伪称已有 | P0 |
| 138 design systems / 44 gates | 上游规划 | docs/UPSTREAM-INVENTORY.md | 不计入本仓库覆盖 | P0 |
| Platform adapters | 规划 | README.md | 不宣称跨平台验证 | P1 |
| Knowledge / retrieval | 尚未实现 | 基线树 | 结构化注册表与本地检索 | P0 |
| CLI / tests / CI | 尚未实现 | 基线树、Actions 0 runs | 增量建立 | P0 |
| Browser / eval | 尚未实现 | docs/RELEASE-CRITERIA.md | 后续真实验证，不伪造 | P0/P1 |
| Attribution | 存在 | LICENSE, UPSTREAM.md | 保留 MIT 与上游出处 | P0 |

## ADR-001
采用 JSON + JSON Schema + Python 标准库检索，jsonschema 仅用于校验。
注册表为领域事实的单一机器入口；生成索引，不维护第二份表。
当前 L1，部分来源仅支持局部主张；所有记录尚无完整独立验证。候选别名不是标准定义。
不复制私有通用实验契约；外部契约版本冻结与可公开分发策略待确认。
上游代码移植与本次领域知识新增分开，避免与已有 PR 冲突。

## 验证边界
本轮基线审计读取 main、PR #1 树及近期历史；未运行上游测试。
CI 应在本分支运行后记录真实结果。检索 golden 为开发集，不是独立盲评。

## v1.1 incremental checkpoint

Source registry retains 70 IDs, 8 partial source verifications, 62 pending and 0 complete. Source verification is distinct from implementation maturity. Development v1.1 contains 36 scenarios; no independent held-out data. Reported gate success is not a generalization claim; forbidden labels require further real coverage. Order uses SQLite and an explicit operation state machine; deterministic browser oracle compares frozen original source with candidate. Chat and drag remain partial teaching prototypes, not production or real-device certification. Live Agent session Not Run; see evals/agent/task-002.md. Private external contract not copied; compatibility has not been verified. No main or PR #1 merge. Further source research, independent evaluation, async and device scenarios, accessibility/performance and learning work remain open.
