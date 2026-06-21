---
name: daliuren-iterative-divination
description: Use for 大六壬解课、课盘结构核对、古籍依据检索、fresh 模式独立断课、类案复盘和反馈学习。Default to fresh mode for new divination questions: do not read memory/casebook.jsonl or memory/feedback_log.jsonl unless the user explicitly asks for 历史案例、类案、复盘旧案 or 反馈学习.
---

# 大六壬迭代解课 Skill

## 使用场景

当用户要求进行大六壬解课、课盘复盘、古籍依据检索、案例记录或基于反馈校正判断时，使用本 skill。

本 skill 的核心定位是：**新课独立判断，旧案只做可选复盘材料**。

默认原则：

1. 以用户提供的完整课盘为准；
2. 新课先用课盘结构与古籍依据解释；
3. 默认不读取、不检索、不引用 `memory/casebook.jsonl` 和 `memory/feedback_log.jsonl`；
4. 只有用户明确要求“参考历史案例 / 类案 / 复盘旧案 / 看之前准不准”时，才可调用历史案例；
5. 历史案例不得覆盖当前课盘判断，只能放在“类案参考”或“事后复盘”小节；
6. 区分“古籍原文依据、当前课盘推断、历史案例类比、不确定点”；
7. 对亲密关系、健康、财务、法律等高风险问题保持边界，不输出操控、施压或确定性承诺。

## 目录约定

```text
SKILL.md
scripts/                         # 检索、建库、案例写入、反馈更新脚本
examples/                        # 脱敏示例
memory/                          # 本地私有案例与反馈；默认不参与新课解读
resources/books_raw_md/           # 新增 Markdown 原始书籍，一书一 md
resources/books_corrected/        # 可检索的校订文本，txt/md 均可
resources/books_metadata/         # 书籍 manifest
resources/index/                  # 由 ingest_books.py 生成的 chunk 索引
resources/templates/              # 输入、输出、学习协议模板
resources/schemas/                # JSON schema
resources/reports/                # OCR/文本质量报告，可选
```

大批量古籍 Markdown 不要放在 `memory/`，也不要直接塞进 `examples/`。应放在：

```text
resources/books_raw_md/书名.md
```

经过人工清理、去页眉页脚、去 OCR 噪声、统一标题层级后，再放到：

```text
resources/books_corrected/书名.md
# 或
resources/books_corrected/书名.txt
```

随后运行：

```bash
python scripts/ingest_books.py
```

生成或更新：

```text
resources/index/book_chunks.jsonl
resources/index/book_stats.json
```

## 运行模式

### A. fresh 模式：默认新课模式

这是默认模式。用于用户提出一个新的占事或新课盘时。

必须遵守：

- 不读取 `memory/casebook.jsonl`；
- 不读取 `memory/feedback_log.jsonl`；
- 不运行 `list_cases.py`、`summarize_learning.py` 或任何类案检索；
- 不把旧案结论、旧案反馈、旧案风格带入当前判断；
- 只允许使用当前课盘、用户提供信息、古籍索引和通用六壬规则；
- 输出末尾说明：“本次为 fresh 模式，未调用历史案例。”

### B. literature_only 模式：只检索古籍

当用户要求“只给文献依据 / 不要主观断语”时使用。

必须只输出：

- 检索词；
- 书名；
- chunk_id；
- 原文短摘录；
- 与课盘字段的对应关系；
- 文本质量或需复核处。

### C. analogical_case 模式：类案参考模式

只有用户明确说出以下意图之一时才能使用：

- “参考之前案例”；
- “找相似案例”；
- “和以前那个课比一下”；
- “用历史反馈校正一下”；
- “复盘旧案”。

使用顺序必须是：

1. 先完成 fresh 模式的独立判断；
2. 再单独列出“类案参考”；
3. 每个类案必须列出 `case_id`、相似点、差异点、反馈状态；
4. 类案只能调整置信度和风险提示，不能直接替代当前课盘结论。

### D. posthoc_learning 模式：事后反馈学习

用于用户给出真实结果后进行复盘。

必须区分：

- 原判断命中的部分；
- 原判断偏差；
- 现实事件中不可由课盘推出的部分；
- 是否需要更新规则权重；
- 是否只是个案巧合，不能上升为通则。

## 新课解课流程

### 1. 先检查课盘完整性

若用户只给起课设置页、时间、报数、截图局部，而没有完整四课三传，则不能正式解课。应先列出已知信息和缺失信息。

完整课盘至少应尽量包含：

- 事项内容；
- 起课时间；
- 排盘工具与起课配置；
- 日柱、时柱、月将、旬空；
- 四课；
- 三传；
- 天将；
- 课体；
- 年命、行年，如有。

### 2. 记录起课方式

每个案例应记录：

- 起课工具；
- 起课时间；
- 真太阳时；
- 活时方式：当前时间 / 报数 / 随机；
- 报数数值，如有；
- 换将方式：交节 / 中气；
- 贵人求法：甲戊庚牛羊 / 甲羊戊庚牛 / 其他；
- 贵神类型：卯酉区分 / 白天 / 夜晚；
- 涉害类型：孟仲季 / 深浅；
- 出生年份、性别、年命、行年；
- 原始截图路径或说明。

### 3. 文献检索顺序

解课前先构造关键词：占事类型、课体、发用、三传、用神/类神、空亡、天将、合冲刑害破、旺相休囚死等。

优先级：

1. 《毕法赋》：规则、课体、空亡、三传纲领；
2. 《壬归》：四课三传、发用、用神、日干日支关系；
3. 《大六壬指南》：分类占断；
4. 《大六壬断案疏正》：案例、取象、应期；
5. 其他汇编类文献：补充和校验。

检索示例：

```bash
python scripts/retrieve_for_divination.py --base "婚姻 六合 空亡 初传 申 中传 亥 末传 寅" --top-k 5
```

或限定某书：

```bash
python scripts/retrieve_passages.py --book 壬归 --query "三传 发用 用神 空亡 日干 日支" --top-k 8
```

### 4. 输出格式

建议按以下结构回答：

```text
一、课盘结构核对
二、文献依据
   - 书名
   - chunk_id
   - 原文短摘录
   - 与当前课盘的对应关系
   - 文本质量说明
三、结构判断
四、占事结论
五、风险与不确定点
六、观察窗口 / 应期线索
七、历史案例使用声明
   - fresh 模式：本次未调用历史案例
   - analogical_case 模式：列出调用的 case_id 与影响范围
八、后续反馈记录建议
```

不得只写“古书说”而不给书名、chunk_id 或短摘录。OCR 文本引用应标明“建议对照原 PDF 复核”。

## 案例写入与同盘去重

案例写入只发生在答复完成后，且最好经过用户同意。写入 `memory/casebook.jsonl` 前，应使用 `scripts/add_case.py` 自动计算 `plate_hash`。

同一课盘的判断依据：

- 日柱；
- 时柱；
- 月将；
- 旬空；
- 四课；
- 三传；
- 天将；
- 课体。

若同盘但问题不同，标记为 `question_variant`。
若同盘但起课方式不同，标记为 `method_variant`。
若同盘且同一主题连续追问，标记为 `follow_up_question`。
只有 `primary_case` 可参与主权重统计。

添加案例示例：

```bash
python scripts/add_case.py --input memory/incoming_cases/example_case.json
```

## 反馈学习

反馈只能作为事后校正依据，不得在新课 fresh 模式中自动调用。记录时至少包含：

- 对应 case_id；
- 反馈时间；
- 现实事件；
- 与原判断的匹配/偏差；
- 是否改变规则权重；
- 是否需要标记为异常样本。

反馈学习的结果应进入 `memory/version_log.md` 或规则备忘，不得直接改写成“所有类似课都必然如此”。

## 防污染规则

严禁以下做法：

1. 新课一开始就检索旧案例；
2. 用旧案例中的人物关系、情绪走向、具体事件套到当前用户；
3. 因某个旧案反馈命中，就把同类课全部判为同一结果；
4. 把 `memory/casebook.jsonl` 当作知识库与古籍同级使用；
5. 在没有声明的情况下混入“以前案例显示……”；
6. 用旧案补齐当前课盘没有给出的信息。

历史案例的正确用途只有三个：

- 同盘去重与归档；
- 用户要求时做类案参考；
- 事后反馈统计，发现高频误判点。

## 安全与表达边界

1. 不输出未经统计校准的 `0.xx` 概率，改用高 / 中高 / 中 / 中低 / 低。
2. 应期只能写观察窗口、触发节点、宜观察时间段，不能写成必然结果。
3. 亲密关系问题只判断关系推进机会、成熟度与风险；必须以双方明确自愿为前提。
4. 健康、法律、财务问题必须提示现实专业渠道，不把术数判断作为唯一依据。
5. 若文献、案例和课盘结构冲突，应明确说明冲突，不强行给确定答案。

## 维护规则

公开版本不要提交：

- `memory/casebook.jsonl` 的真实案例；
- `memory/feedback_log.jsonl` 的真实反馈；
- `memory/incoming_cases/*.json` 的真实待处理问课；
- `scripts/__pycache__/`；
- `resources/logs/`；
- 原始 OCR 中间文件；
- 含个人姓名、截图路径、具体感情/亲密问题的数据。

推荐提交：

- `SKILL.md`；
- `scripts/*.py`；
- `resources/templates/`；
- `resources/schemas/`；
- `resources/books_metadata/book_manifest.yaml`；
- 脱敏示例；
- 质量可接受的公开古籍文本与索引。
