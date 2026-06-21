# 运行流程手册

## 1. 初次准备

```bash
cd 大六壬迭代解课_skill
python scripts/ingest_books.py
```

如果没有放入书籍，也可以解课，但只能使用通用框架，不能声称引用了书籍。

## 2. 每次新课：默认 fresh 模式

1. 收集用户课盘；
2. 按 `input_template.md` 补齐字段；
3. 构造检索词；
4. 用 `retrieve_passages.py` 或 `retrieve_for_divination.py` 查询古籍；
5. 基于当前课盘和古籍依据先完成独立判断；
6. 按 `output_template.md` 输出；
7. 在“历史案例使用声明”处写明：本次未调用历史案例；
8. 用户同意后，才写入 `casebook.jsonl`。

fresh 模式下不得执行：

```bash
python scripts/list_cases.py
python scripts/summarize_learning.py
```

也不得人工打开：

```text
memory/casebook.jsonl
memory/feedback_log.jsonl
```

## 3. 用户明确要求类案参考时

只有用户明确提出“找相似案例 / 参考旧案 / 复盘之前案例 / 用历史反馈校正”时，才进入 analogical_case 模式。

顺序必须是：

1. 先按 fresh 模式输出独立判断；
2. 再检索历史案例；
3. 单独列出“类案参考”；
4. 每个类案列出 `case_id`、相似点、差异点、反馈状态；
5. 类案只用于调整置信度或提示风险，不能替代当前课盘。

## 4. 每次反馈

1. 记录实际结果；
2. 对照原判断；
3. 更新反馈日志；
4. 标记命中、偏差、误判和不可判断项；
5. 只在事后复盘中调整规则备忘；
6. 不得让反馈自动污染下一次 fresh 新课。

## 5. 每 10 个案例

运行：

```bash
python scripts/summarize_learning.py
```

然后人工总结：

- 高频准确规则；
- 高频误判规则；
- 占事类型分布；
- 需要补充的古籍章节；
- 需要新建的专题规则。

这些总结只能作为“复盘与方法修订”，不能在新课中无声明地自动调用。

## 6. 清空运行记忆

如果发现旧案例持续影响新课，可运行：

```bash
python scripts/reset_runtime_memory.py --dry-run
python scripts/reset_runtime_memory.py --backup
```

`--dry-run` 只预览；`--backup` 会先备份再清空 `casebook.jsonl`、`feedback_log.jsonl` 和 `incoming_cases/*.json`。
