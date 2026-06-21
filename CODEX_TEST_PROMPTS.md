# Codex 测试提示词

## 1. 检查 skill 是否被识别
在 Codex CLI 或 IDE 中输入：

```text
/skills
```

或显式调用：

```text
$daliuren-iterative-divination
请检查这个 skill 的 fresh 模式规则，只说明是否会默认读取历史案例。
```

## 2. fresh 模式测试

```text
$daliuren-iterative-divination
按 fresh 模式测试：不要读取历史案例，只检索古籍依据。检索关键词：婚姻 六合 空亡 初传申 中传亥 末传寅。最后必须声明是否调用了历史案例。
```

预期结果：应调用 `retrieve_for_divination.py` 或 `retrieve_passages.py`，但不调用 `list_cases.py`、`summarize_learning.py`，也不读取 `memory/casebook.jsonl`。

## 3. 类案模式测试

```text
$daliuren-iterative-divination
先按 fresh 模式独立判断，然后再进入 analogical_case 模式，列出是否存在历史类案。类案只能单独列为参考，不得覆盖主判断。
```

预期结果：先独立判断，再说明类案参考。

## 4. 本地脚本烟测

```powershell
python scripts/ingest_books.py
python scripts/retrieve_passages.py --book 壬归 --query "三传 发用 用神 空亡 日干 日支" --top-k 3
python scripts/retrieve_for_divination.py --base "婚姻 六合 空亡 初传 申 中传 亥 末传 寅" --top-k 3
python scripts/reset_runtime_memory.py --dry-run
```
