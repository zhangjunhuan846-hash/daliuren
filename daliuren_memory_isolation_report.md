# 大六壬 Skill 记忆污染修复报告

生成时间：2026-06-21T11:41:00

## 问题判断

你遇到的“之前案例一直影响新的使用”，不是古籍索引问题，而是运行策略问题：旧案例被放在 `memory/` 中后，skill 在新课流程里把“检索 casebook 中相似案例”列为常规步骤，导致新问题受到旧案例牵引。

## 已做修复

1. 重写 `SKILL.md`：新增 `fresh`、`literature_only`、`analogical_case`、`posthoc_learning` 四种模式。
2. 默认模式改为 `fresh`：新课不得读取 `casebook.jsonl` 和 `feedback_log.jsonl`。
3. 修改 `resources/templates/operation_manual.md`：删除“每次解课都检索 casebook”的流程。
4. 修改 `resources/templates/retrieval_rules.md`：历史案例降为 E 级证据，只能在用户明确要求时使用。
5. 新增 `resources/templates/memory_policy.md`：规定历史案例调用条件和声明格式。
6. 新增 `resources/templates/fresh_divination_checklist.md`：每次新课前防污染检查。
7. 新增 `scripts/reset_runtime_memory.py`：可备份并清空本地运行记忆。
8. 更新 `README.md` 和 `.gitignore`。

## 使用建议

新课时直接说：

```text
按 fresh 模式解这个课，不参考历史案例。
```

要复盘旧案时再说：

```text
先独立解课，再参考历史类案，但类案单独列出。
```

## 本地清空旧记忆命令

```bash
python scripts/reset_runtime_memory.py --dry-run
python scripts/reset_runtime_memory.py --backup
```

`--backup` 会先保存到 `memory_backups/`，再清空 `casebook.jsonl`、`feedback_log.jsonl` 和 `incoming_cases/*.json`。
