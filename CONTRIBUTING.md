# 贡献指南（Contributing）

欢迎提交 Issue、PR 或文档改进。本项目是一个 **双 Skill 插件**（主 skill `project-context-architect` + 配套 skill `skills/product-grill/`）——贡献的本质是改进“代理如何对齐产品意图并维护项目上下文”这套协议。

## 本地开发

无需安装任何依赖，Python 3.10+ 即可（脚本为纯标准库）：

```bash
python -B scripts/lint_skill.py          # 结构自检：必需文件、链接、独立子技能边界、编码、发布配置
python -B scripts/check_discovery.py     # 离线发现与安装入口校验（主 skill + product-grill）
python -B scripts/check_fixture.py       # 确认演练夹具仍处于"故意损坏"状态
python -B -m unittest discover -s scripts -p "test_*.py" -v
python -B scripts/check_project_context.py examples/bootstrap --strict-warnings
```

## 修改纪律

1. **先读再改**：改动涉及权威模型 / 三模式 / 配套技能时，先读 [SKILL.md](SKILL.md)、[references/authority-model.md](references/authority-model.md)、[references/protocol-templates.md](references/protocol-templates.md) 与 [skills/product-grill/SKILL.md](skills/product-grill/SKILL.md)，保持概念一致性（一事实一主、当前真相与历史分离、权威完成门、配套技能独立自包含）。
2. **脚本只做结构断言**：`scripts/` 只检查确定性结构；语义级验收（fresh-session 7 问、冲突消解质量、报告字段）由 agent 在对话中完成。新增确定性检查时，增加会失败的反例；不要用固定措辞匹配代替行为验证。
3. **真实项目检查**：`check_project_context.py` 必须保持只读、有界且不跟随项目外链接。新增启发式只产生复核提示，不自动改写权威；测试覆盖正确输入、错误输入和读取边界。
4. **夹具勿在原位重构**：演练 REFACTOR 时先复制 `fixtures/messy/` 到临时目录，验证后删除。
5. **发布文件属于仓库**：`README.md`、`LICENSE`、`CHANGELOG.md` 等发布配套是仓库一部分，删除或改名需在 PR 中说明理由。

## 提 PR

1. 先在 [Issues](https://github.com/Sayno-sf/Project-context-architect/issues) 说明意图（改动类型、影响面），避免重复劳动。
2. 分支命名建议：`fix/`、`feat/`、`docs/` 前缀。
3. 提交前本地跑通上述脚本 + `verify_refactor.py` 对演练副本的验收。
4. PR 描述写清：改了什么、为什么、验证方式。

## 语言约定

- 面向人的分发与贡献文档：**中文为主**（可中英混合）。
- 核心执行文件（`SKILL.md`、`references/`、`skills/product-grill/`、`examples/`）：保持**英文**，以保证各平台 agent 触发与执行一致。
- 新增关键词/概念请中英并注，便于全球贡献者对齐术语。

## 许可证

贡献即表示你同意你的内容按 [MIT](LICENSE) 授权。
