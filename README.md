# Project Context Architect

**给项目里的每条重要事实一个固定位置，让 AI 和开发者知道该信哪份文档。**

Project Context Architect 帮你整理项目规则、当前进度、架构、运行手册和历史决策。事实变化时，更新负责这件事的文档，让其他摘要指向它。换一个会话或换一个 Agent，从仓库就能接上工作。

**中文** | [English](README.en.md)

[![CI](https://github.com/Sayno-sf/Project-context-architect/actions/workflows/ci.yml/badge.svg)](https://github.com/Sayno-sf/Project-context-architect/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 什么时候用

- **文档互相矛盾**。功能已经完成，旧计划仍写着待实现。把现状写回项目状态页，保留旧计划供追溯。
- **项目目录变乱**。整理过期说明和重复索引，先识别测试、打包脚本或运行时仍在使用的文件。
- **需要接手工作**。让新会话先读协作规则和当前状态，再按任务查相关章节。日常维护只更新受影响的事实。

## [v0.6.0](https://github.com/Sayno-sf/Project-context-architect/releases/tag/v0.6.0) 新增了什么

| 你想确认的事 | 怎么检查 |
|---|---|
| 状态页更新后，启动入口或配置又改过吗？ | `--since-state` 列出本地 Git 中后续非 Markdown 文件的净变化数量和样例，供人工核对。 |
| 拆分文档后，旧链接还能打开吗？ | `--audit-links` 检查指定目录及文件的链接与锚点。归档内容不参与当前状态判断，仓库外引用会单独列出。 |
| 链接能打开，却跳到了另一份同名文件？ | [迁移检查](references/project-checks.md#verify-a-tracked-move-batch)根据旧路径和新路径的映射，对照 Git 基线核对正文、目标和附件字节。 |

默认检查现在也识别 `.architect/PRODUCT.md`。[查看使用示例](#进阶使用) · [完整更新记录](CHANGELOG.md)

## 安装

选择你使用的平台。默认安装**完整仓库目录**，保留内部结构；直接安装 skill 时，目录名使用 `project-context-architect`。

### 通用 Skills CLI

已安装 Node.js/npm 时，可通过 Skills CLI 安装。按提示选择支持的 Agent 和安装范围；实际加载方式仍取决于该 Agent。

```bash
npx skills add Sayno-sf/Project-context-architect --skill project-context-architect
# 如需同时安装配套的需求访谈 skill（product-grill）：
npx skills add Sayno-sf/Project-context-architect --full-depth --skill product-grill
```

只查看仓库能识别出哪些 skill，不安装（加 `--full-depth` 同时列出配套的 `product-grill`）：

```bash
npx skills add Sayno-sf/Project-context-architect --full-depth --list
```

请核对来源为 **`Sayno-sf/Project-context-architect`**，避免与其他仓库的同名 skill 混淆。目录检索是否返回本仓库，与 GitHub 直接安装是两项独立检查；维护者可按[检索检查说明](PLUGIN.md#discovery-checks)复核。

### Codex

在支持本地 skills 的 Codex 中发送：

```text
使用 skill-installer，从以下仓库的根目录安装 project-context-architect：
https://github.com/Sayno-sf/Project-context-architect
保留完整目录。如果已经安装，先备份旧版再更新，并告诉我实际安装位置。
```

如需同时启用配套 skill `product-grill`，再将仓库中的自包含子目录 `skills/product-grill/` 独立安装/复制到本地 skills 目录并命名为 `product-grill`。

### Claude Code

在终端运行（插件包内包含主 skill `project-context-architect` 与 `skills/product-grill/`）：

```bash
claude plugin marketplace add Sayno-sf/Project-context-architect
claude plugin install project-context-architect@project-context-architect-marketplace
```

### 其他支持本地 skills 的助手

从 [Releases](https://github.com/Sayno-sf/Project-context-architect/releases) 下载源码包并解压，将完整目录命名为 `project-context-architect` 放进该助手支持的 skills 目录；如需同时使用 `product-grill`，将其中自包含的 `skills/product-grill/` 复制为同级目录 `product-grill`。具体加载方式取决于平台。

安装后确认助手能找到这个 skill，再打开目标项目使用。更多安装与验证说明见 [PLUGIN.md](PLUGIN.md)。

## 第一次使用

在项目会话中选择一条提示词，按实际情况补充范围。

### 1. 先检查，不改文件

```text
使用 project-context-architect 检查这个项目的交接文档，只读。
指出过期状态、重复事实和缺失入口，给出文件位置及最小修正建议。
```

你会得到一份注明检查范围的报告。检查本身不会修改文件或归档资料。

### 2. 建立或整理项目文档

```text
使用 project-context-architect 整理项目文档。代码只读，可以核对实现。
保留项目规则和有价值的历史。合并重复说明，检查迁移前后的链接与附件。
删除文件或目录前，先说明具体路径、理由和保留方案，等我批准。
```

如果你只希望检查文档，请明确写“只读 L0 和按需读取的 L1，不读代码”。这种情况下，助手会说明文档的记录范围，保留尚未核实的运行状态。

### 3. 完成工作后更新状态

```text
使用 project-context-architect，根据本轮已经验证的改动更新项目文档。
只核对受影响的章节和关联摘要，替换过期事实；没有事实变化就不写回。
```

例如，修复已验证后，相关问题清单和下一步不应继续写“待修复”；上线状态仍需要对应的部署证据。日常小更新不要求每次重读整份文件或执行完整交接检查。

### 4. 从零对齐产品规格（使用配套 `product-grill`）

```text
使用 product-grill 对这个项目做一次一问一答的需求访谈（每轮只问一个决策并给推荐默认值），
确认产品边界、核心流程和验收标准后再写入 .architect/SPEC.md（需要分阶段再建 .architect/ROADMAP.md），
并登记到现有项目上下文中。
```

## 跨平台接力

你明确让另一个平台的 Agent 接手时，它承接当前任务的整合职责，读取现有状态和可用工作总结，只核对相关变化。无需 Git、额外角色文件或重复完整验收。确实并行时，约定各自负责的文件和一位整合者，避免同时改写同一文件。

## 会生成或维护什么

项目上下文默认集中到 `.architect/`，根目录保留 `AGENTS.md` 等平台入口和 `README.md`。常见分工如下：

| 文件 | 负责说明 |
|---|---|
| `AGENTS.md` 或现有同类入口 | 协作规则，以及新会话先读什么 |
| `.architect/PROJECT_STATE.md` | 当前状态、正在做的事、已知问题和下一步 |
| `.architect/ARCHITECTURE.md` | 当前组件、入口、数据流和职责边界 |
| `.architect/RUNBOOK.md` | 环境、启动、测试和排查方法 |
| `.architect/DECISIONS.md` | 值得长期保留的决策理由 |
| `.architect/SPEC.md`（可选） | 产品目标、核心流程、范围边界与验收标准（意图权威） |
| `.architect/ROADMAP.md`（可选） | 宏观阶段里程碑与优先级（不与 `PROJECT_STATE.md` 重复记日常任务） |
| `.architect/PRODUCT.md` 或已有的 `PRODUCT_RULES.md` | 产品行为、界面约定与权限边界 |
| `.architect/history/` | 已归档的方案、评审和状态快照 |

**L0** 是协作入口和当前状态。**L1** 是按任务查阅的专题文档。已有同类文档就沿用，缺少实质内容时无需建空文件。日常跳过历史资料，需要确认某项决定或验收时再沿链接查证。

配套技能 [`product-grill`](skills/product-grill/SKILL.md) 通过一问一答澄清需求。你确认范围和验收标准后，它会写入产品规格，必要时补充路线图，并将入口登记到项目上下文。

想看具体样子，可以打开[虚构项目示例](examples/bootstrap/)。其中的功能和验证结果仅用于演示文档写法。

## 使用边界

- **检查默认只读。** 修改或归档须属于你的请求范围；这个 skill 管理项目上下文，不负责业务实现。
- **文档检查不等于事实认证。** 自动脚本检查结构、链接和部分可疑表述；语义、产品意图和线上运行状态仍需对应证据。
- **安装不等于自动接管项目。** 它不会在后台监控仓库，也不会自动替换已有项目的协议或安装 CI。需要时在对应项目中明确提出。

## 进阶使用

日常使用走增量维护；需要明确指定范围时，可使用 `BOOTSTRAP`（建立体系）、`REFACTOR`（整理体系）或 `CHECK`（检查）。

- [增量维护流程](references/maintenance.md) · [文档职责与事实归属](references/authority-model.md) · [协议与文档模板](references/protocol-templates.md)
- [BOOTSTRAP](references/bootstrap.md) · [REFACTOR](references/refactor.md) · [CHECK](references/check.md) · [product-grill](skills/product-grill/SKILL.md)
- [完整交接的七问检查](references/fresh-session-test.md)

从本技能所在目录运行。需要 Python 3.10 或更高版本，仅使用标准库。将 `/path/to/project` 换成项目路径，按需要选择命令。

```bash
# 默认检查权威文档
python -B scripts/check_project_context.py /path/to/project

# 查看上次提交状态页后，哪些文件又发生了变化
python -B scripts/check_project_context.py /path/to/project --since-state

# 归档或改名前后，核对实际存在且获准检查的目录和文件
python -B scripts/check_project_context.py /path/to/project --audit-links .architect --audit-links docs --audit-links README.md --json
```

`--since-state` 仅比较本地已提交的变化。工作区改动需要另查。`--audit-links` 可以重复使用，按需指定范围。输出会区分权威文档、仅查链接的补充文档和未检查的仓库外引用。即使结构检查通过，也要分别核实构建、服务加载和用户验收。

[结果解释、配置与 CI](references/project-checks.md) · [批量迁移核对](references/project-checks.md#verify-a-tracked-move-batch)

维护本 skill 的回归命令见 [scripts/README.md](scripts/README.md)。其中 `verify_refactor.py` 仅用于验收演练夹具的重构副本，不能用于任意项目。

[更新记录](CHANGELOG.md) · [贡献指南](CONTRIBUTING.md) · [MIT License](LICENSE)
