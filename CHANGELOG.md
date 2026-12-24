# Changelog

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 与语义化版本（[SemVer](https://semver.org/lang/zh-CN/)）。

## [Unreleased]

- 计划提交 [Anthropic 官方插件目录](https://github.com/anthropics/claude-plugins-official)（仓库公开后走提交表单）。

## [0.6.0] - 2026-12-24

### Added

- 真实项目检查器默认识别 `.architect/PRODUCT.md`。可选 `--audit-links PATH` 复核指定文件与目录的链接，单列覆盖范围、行号、锚点和未检查的外部引用。
- 可选 `--since-state` 提示状态页最后一次提交后哪些非 Markdown 路径有变化，仅作复核线索。
- 新增 `scripts/check_moves.py`，根据迁移清单与本地 Git 基线检查原文、链接目标和附件字节。原有两文件检查器仍可单独分发。

### Changed

- 批量整理前区分文档、脚本依赖和生成证据。合并索引核对独有内容，保留用户约定的删除审批范围，修复迁移文件的双向链接。
- 说明首次准备、复用服务、重载和验收的不同证据要求。补齐 Markdown 标题、代码围栏、链接括号及夹具文件集合保全测试。

## [0.5.0] - 2026-12-11

### Added

- 同插件新增配套 skill **`product-grill`**（`skills/product-grill/`）：融合 grill-me 逐分支一问一答（带推荐默认值）与计划收敛门禁，产出适配 `.architect/` 布局的 `SPEC.md` 与可选 `ROADMAP.md`，并自动登记到根协议与 `PROJECT_STATE.md`（完全自包含，支持独立安装）。
- 在 `project-context-architect` 中引入可选意图权威层（`.architect/SPEC.md`、`.architect/ROADMAP.md`）、**作用域受限的意图冲突确认门禁**（仅在功能/范围/契约/方向变更前检查，冲突先暂停确认、先改指导书再写代码），以及缺失产品指导书时的**软提示**（不强制建空文档）。
- 机械检查器 `check_project_context.py` 默认可选范围新增 `.architect/SPEC.md`、`.architect/ROADMAP.md` 与顶层 `.architect/specs/*.md`（非递归，不存在不报错，存在即校验链接与结构）。
- 新增 L1 晋升触发机制（首次出现可运行命令、多模块架构或持久技术/产品决策时在日常维护内自动建档、登记并清理对应晋升条目，三者建齐后移除整节）。
- 拆分 `references/protocol-templates.md`，将目标项目 `AGENTS.md` 协议模板、最小文档骨架和历史归档标注从 `authority-model.md` 解耦。
- `lint_skill.py` 与 `check_discovery.py` 扩展覆盖配套 `skills/product-grill/` 的 frontmatter、`openai.yaml`、独立链接边界及 `--full-depth` 安装入口校验。

### Changed

- 全面优化提示词 token 效率与防反复重读规则：明确单会话内无外部修改/压缩禁止重读、以变更类别影响矩阵替代开放式别名搜索焦虑句、长 L1 先查标题按节读取、改名查 `history/` 仅看匹配行，并显著精简注入目标项目根 `AGENTS.md` 的常驻协议体量。
- 升级说明（旧项目兼容）：已按 `.architect/` 布局整理过的老项目完全向后兼容，无需重跑全量重构；按需仅刷新根目录 `AGENTS.md` 中的两段协议即可享受更低 L0 开销与新门禁。

### Fixed

- 修正 Markdown 标题重复后缀碰撞引发的误报断锚检查（PR #1）。

## [0.4.3] - 2026-11-22

### Changed

- 普通进展在对话里汇报。有事实变化时更新对应文档，需要单独交付或保存原始证据时才另写报告。
- 新会话默认跳过归档和旧笔记。当前任务引用阶段报告里的验收条件时，只读对应段落。
- 决策和排障条目可以用相对链接、外部固定链接或记录编号指向原件。移动文件或改标题时，也按旧文件名或锚点核对历史回链。

## [0.4.2] - 2026-11-09

### Added

- 通用 Skills CLI 安装与只读枚举入口，显式标明规范仓库来源。
- 离线发现检查、只读联网检索检查及模拟响应回归，区分未命中、同名结果和服务不可用。
- 手动检索诊断工作流与仓库简介/Topics 的维护配置。

### Changed

- 中英文简介、skill 描述与插件元数据补充跨会话上下文、跨 Agent 交接和文档漂移场景；保持现有执行规则不变。

## [0.4.1] - 2026-11-09

### Fixed

- 集成配置样例保留默认文件发现，避免只检查入口和状态文件、漏掉运行说明等权威文件。
- 默认检查范围补齐已有的 `.architect/CURRENT_SPRINT.md`，未创建的可选文件仍不报错。
- 明确显式 `documents` 会替换完整检查清单，补充旧配置调整说明及范围漏检回归测试。

## [0.4.0] - 2026-11-09

### Changed

- 默认将项目状态、架构、运行说明、决策和上下文历史集中到 `.architect/`，保留根目录 Agent 入口。
- 检查器、示例、模板和演练验收同步新布局；检查器不再自动使用根目录状态文件，自定义路径仍可显式配置。
- 增加跨平台轻量接力：用户指定接手即承接整合职责，按需核对相关变化，仅实际并行时协调文件范围；不引入锁、看板或额外审批。
- 更新 GitHub 仓库链接至 `Sayno-sf/Project-context-architect`。

## [0.3.1] - 2026-10-22

### Changed

- 日常维护默认增量核对：受影响章节、新证据、关联摘要和批次 diff；不要求每次写入通读全文。
- 完整七问限于初始化、广泛重构与交接验收；局部检查不宣称整体 GOOD，无变化不强制写回或输出空报告。
- 精简主入口和重复规则，按需读取示例及检查器/CI 说明；同步可独立使用的项目协议模板。
- 明确无实现的新项目可以如实声明缺少架构/运行入口，不为通过检查创建空文档。

## [0.3.0] - 2026-10-22

### Added

- 面向真实项目的只读检查器：指定权威范围、章节/链接/入口检查、JSON 输出和 Git 基线增长比较。
- 体量、交付日记、重复段落及待办/完成语言的复核提示；明确机械通过不代表语义或部署通过。
- 可自定义文件名及中文章节的配置、项目内独立安装和 CI 样例；不自动安装 hook 或修改其他项目。
- 真实项目检查器的读取边界、只读性、反例与退出码回归。

### Changed

- 权威维护要求先核对“旧事实 → 新证据 → 需撤下的旧摘要”，再替换当前状态。
- 项目完成协议引用已安装的本地检查命令，并保留独立交接验收与自查的区分。
- 修复并验证 CI 步骤换行，增加真实项目示例检查。

## [0.2.0] - 2026-10-22

### Changed

- CHECK 默认只读，修复须属于用户请求；报告注明范围，允许审计完成但健康度仍待处理。
- 日常维护替换当前事实并清理过期摘要，区分源码、构建、运行与验收；按阅读成本控制上下文。
- 项目协议内置带证据的七问检查，脱离 skill 安装路径仍可使用；保留必要的平台适配入口与运行时消费者契约。
- 示例改为自洽、链接完整的文档集；明确虚构验证标签，不重复手写交接状态。

### Fixed

- REFACTOR 验收逐项核对全部历史正文及业务/测试/依赖原件，支持 GEMINI 和自定义入口。
- 链接检查覆盖章节锚点和示例；以结构及反例回归替换固定措辞检查。
- marketplace 移至 `.claude-plugin/marketplace.json` 并补 owner；插件自带根 skill 路径。修正本地试载和 Windows 副本命令。
- 夹具期望不再虚构可运行 CLI 或强制 GOOD；增加行为演练标准。

## [0.1.0] - 2026-10-11

### Added

- 三种模式：**BOOTSTRAP**（最小权威集建立）、**REFACTOR**（上下文收敛与历史归档）、**CHECK**（交接就绪检查）。
- 权威模型：一事实一主、当前真相与历史分离、分类感知冲突验证、权威完成门。
- Agent 约定文件命名通用化：默认 `AGENTS.md`，可复用平台等价文件（`CLAUDE.md` / `COPILOT.md` / `GEMINI.md` 等），禁止并行约定文件。
- 交接就绪测试：`references/fresh-session-test.md` 7 问清单。
- 金标准示例：`examples/bootstrap/`（虚构 remindr 项目）。
- 回归夹具：`fixtures/messy/` 故意损坏参考项目 + `scripts/` 确定性验收脚本（`lint_skill.py` / `check_fixture.py` / `verify_refactor.py`）。
- 插件分发资产：`.claude-plugin/plugin.json`、`marketplace.json`、`PLUGIN.md`（官方目录 / 自建 marketplace / 本地安装三种接入）。
- 发布配套：README（中英混合、中文为主）、MIT LICENSE、CHANGELOG、CONTRIBUTING、CI workflow。

### Fixed

- `lint_skill.py` 对 `references/authority-model.md` 中指向目标项目根目录的模板示例链接加入显式豁免。
