# 大六壬迭代解课 Skill

> 面向 Codex / Agent 的大六壬解课、古籍检索、案例记录与反馈复盘 skill。  
> 本版本的核心目标是：**新课独立判断，旧案隔离调用，古籍证据可追溯，运行数据不污染 skill 本体。**

---

## 1. 这个 skill 用来做什么

这个 skill 适合处理以下任务：

- 根据用户提供的完整大六壬课盘进行结构化解读；
- 从本地古籍文本中检索与当前课盘相关的依据；
- 按固定模板输出“四课三传、用神/类神、空亡、天将、课体、应期线索”等分析；
- 保存脱敏案例，后续用于复盘，而不是默认影响新课；
- 根据现实反馈做事后校正，形成可控的经验积累。

它不适合做这些事：

- 不提供医学、法律、投资等高风险决策的确定性建议；
- 不用历史案例直接替代当前课盘判断；
- 不在新课中默认调用旧案例、旧反馈或个人记忆；
- 不把未经校订的 OCR 文本当作绝对可靠原文。

---

## 2. 核心原则

本 skill 的设计重点不是“越用越像过去的案例”，而是把三类信息严格分开：

| 信息来源 | 位置 | 新课默认是否使用 | 作用 |
|---|---|---:|---|
| 当前课盘 | 用户输入 | 是 | 主判断依据 |
| 古籍文本 | `resources/books_corrected/` 与索引 | 是 | 规则依据、术语依据、旁证 |
| 历史案例 | `memory/casebook.jsonl` | 否 | 只在明确要求类案参考时使用 |
| 反馈记录 | `memory/feedback_log.jsonl` | 否 | 只在事后复盘和规则校正时使用 |

默认新课必须使用 `fresh` 模式：

```text
fresh 模式 = 当前课盘 + 古籍依据 + 通用六壬规则
不读取历史案例，不读取反馈记录，不检索旧案。
```

输出末尾应明确写出：

```text
本次为 fresh 模式，未调用历史案例。
```

---

## 3. 安装到 Codex

### 3.1 推荐安装位置

个人全局 skill 推荐放在：

```text
%USERPROFILE%\.agents\skills\daliuren-iterative-divination\SKILL.md
```

对应 PowerShell 操作：

```powershell
$SkillRoot = "$env:USERPROFILE\.agents\skills"
New-Item -ItemType Directory -Force $SkillRoot

Expand-Archive ".\daliuren_iterative_skill_codex_ready_cn_readme.zip" -DestinationPath $SkillRoot -Force
```

解压后请确认结构类似：

```text
C:\Users\你的用户名\.agents\skills\daliuren-iterative-divination\SKILL.md
C:\Users\你的用户名\.agents\skills\daliuren-iterative-divination\README.md
C:\Users\你的用户名\.agents\skills\daliuren-iterative-divination\scripts\
C:\Users\你的用户名\.agents\skills\daliuren-iterative-divination\resources\
```

如果解压后多了一层目录，例如：

```text
...\.agents\skills\daliuren_iterative_skill_clean\SKILL.md
```

也可以正常使用；但为了清晰，建议把文件夹改名为：

```text
daliuren-iterative-divination
```

### 3.2 检查 Codex 是否识别

在 Codex 里输入：

```text
/skills
```

应该能看到：

```text
daliuren-iterative-divination
```

也可以显式调用：

```text
$daliuren-iterative-divination
请检查这个 skill 的 fresh 模式规则，只说明是否会默认读取历史案例。
```

预期回答应说明：新课默认不读取 `memory/casebook.jsonl` 和 `memory/feedback_log.jsonl`。

---

## 4. 目录结构说明

```text
daliuren-iterative-divination/
├─ SKILL.md                         # Codex 识别 skill 的入口文件
├─ README.md                        # 当前说明文档
├─ CODEX_TEST_PROMPTS.md             # Codex 测试提示词
├─ examples/                         # 脱敏示例，不放真实隐私案例
├─ memory/                           # 本地私有案例与反馈，默认不参与新课
│  ├─ casebook.jsonl                  # 历史案例库，公开版应为空
│  ├─ feedback_log.jsonl              # 反馈记录，公开版应为空
│  ├─ incoming_cases/                 # 待写入案例
│  ├─ rule_bank.yaml                  # 可维护的规则权重/术语表
│  ├─ unresolved_questions.md         # 未解决问题
│  └─ version_log.md                  # 本地迭代记录
├─ resources/
│  ├─ books_raw_md/                   # 新增 Markdown 古籍原文，一书一 md
│  ├─ books_corrected/                # 校订后的可检索古籍，txt/md 均可
│  ├─ books_metadata/                 # book_manifest.yaml
│  ├─ index/                          # 自动生成的检索索引
│  ├─ reports/                        # OCR 或文本质量报告
│  ├─ schemas/                        # JSON schema
│  └─ templates/                      # 输出模板、学习协议、记忆策略等
└─ scripts/
   ├─ ingest_books.py                 # 重建古籍索引
   ├─ retrieve_passages.py            # 指定书籍检索
   ├─ retrieve_for_divination.py      # 面向解课的综合检索
   ├─ add_case.py                     # 写入案例
   ├─ update_feedback.py              # 写入反馈
   ├─ reset_runtime_memory.py         # 备份/清空运行记忆
   └─ ...
```

---

## 5. 古籍 Markdown 应该放哪里

大量 `.md` 古籍不要放进 `memory/`，也不要放进 `examples/`。

推荐流程：

### 5.1 原始 Markdown 放这里

```text
resources/books_raw_md/书名.md
```

适合放：

- 刚从 PDF / OCR / 网页转换出来的 Markdown；
- 还没有完全去掉页眉、页脚、乱码、断行的文本；
- 需要人工复核的原始资料。

### 5.2 校订后文本放这里

```text
resources/books_corrected/书名.md
resources/books_corrected/书名.txt
```

适合放：

- 已经去掉明显 OCR 噪声的文本；
- 标题层级相对清楚的文本；
- 后续可以稳定检索引用的文本。

### 5.3 重建索引

把书放好以后，在 skill 根目录运行：

```bash
python scripts/ingest_books.py
```

生成或更新：

```text
resources/index/book_chunks.jsonl
resources/index/book_stats.json
```

---

## 6. 基本使用方式

### 6.1 新课解读：fresh 模式

推荐提示词：

```text
$daliuren-iterative-divination
按 fresh 模式解这个大六壬课。不要参考历史案例，不读取 casebook 和 feedback_log。
我提供的课盘如下：
【事项】……
【起课时间】……
【日柱/时柱/月将/旬空】……
【四课】……
【三传】……
【天将】……
【课体】……
请先核对课盘结构，再检索古籍依据，最后给出判断和不确定点。
```

输出应包含：

```text
一、课盘完整性检查
二、关键词与古籍检索依据
三、四课三传结构判断
四、占事结论
五、不确定点与风险边界
六、观察窗口 / 应期线索
七、历史案例使用声明
```

### 6.2 只查古籍：literature_only 模式

```text
$daliuren-iterative-divination
只做 literature_only。不要断课，只检索古籍依据。
关键词：婚姻、六合、空亡、三传、发用、末传。
请列出书名、chunk_id、短摘录和对应关系。
```

### 6.3 先独立判断，再参考旧案：analogical_case 模式

只有你明确需要类案时才这样用：

```text
$daliuren-iterative-divination
先按 fresh 模式独立判断。完成后，再进入 analogical_case 模式，查找历史类案。
类案只能单独列为参考，不得覆盖主判断。
```

输出顺序必须是：

```text
1. fresh 独立判断
2. 类案参考
3. 类案与当前课盘的相同点
4. 类案与当前课盘的差异点
5. 类案对置信度的影响
```

### 6.4 事后反馈：posthoc_learning 模式

```text
$daliuren-iterative-divination
这是某个旧案的现实反馈，请进入 posthoc_learning 模式。
case_id：……
原判断摘要：……
现实结果：……
请区分命中、偏差、无法由课盘推出的部分，并说明是否需要更新规则权重。
```

---

## 7. 本地脚本命令

### 7.1 重建古籍索引

```bash
python scripts/ingest_books.py
```

### 7.2 指定书籍检索

```bash
python scripts/retrieve_passages.py --book 壬归 --query "三传 发用 用神 空亡 日干 日支" --top-k 8
```

### 7.3 综合检索解课依据

```bash
python scripts/retrieve_for_divination.py --base "婚姻 六合 空亡 初传 申 中传 亥 末传 寅" --top-k 5
```

### 7.4 检查运行记忆

```bash
python scripts/reset_runtime_memory.py --dry-run
```

### 7.5 备份并清空运行记忆

```bash
python scripts/reset_runtime_memory.py --backup
```

该命令会把旧案例和反馈备份到：

```text
memory_backups/
```

然后清空：

```text
memory/casebook.jsonl
memory/feedback_log.jsonl
memory/incoming_cases/*.json
```

---

## 8. 记忆隔离策略

历史案例污染新课，通常来自三种情况：

1. 新课默认检索 `casebook.jsonl`；
2. 旧反馈被总结成“隐性规则”，在新课中自动套用；
3. 旧案例的情绪、对象、问题类型影响新课表达风格。

本版本通过模式隔离解决：

| 模式 | 用途 | 是否读历史案例 | 是否读反馈 |
|---|---|---:|---:|
| `fresh` | 默认新课 | 否 | 否 |
| `literature_only` | 只查古籍 | 否 | 否 |
| `analogical_case` | 明确要求类案参考 | 是 | 可选 |
| `posthoc_learning` | 事后复盘 | 是 | 是 |

任何新课输出都应该在结尾声明：

```text
本次为 fresh 模式，未调用历史案例。
```

如果调用了历史案例，则必须列出：

```text
调用模式：analogical_case
调用 case_id：……
调用目的：类案参考 / 置信度校正 / 复盘
影响范围：只影响置信度，不覆盖主判断
```

---

## 9. 案例记录规范

真实案例不要直接写进 `README.md`、`SKILL.md` 或 `examples/`。

建议把待保存案例写成 JSON，放入：

```text
memory/incoming_cases/xxx.json
```

再运行：

```bash
python scripts/add_case.py --input memory/incoming_cases/xxx.json
```

案例至少应包含：

```text
case_id
question_type
question_text_sanitized
qike_method
plate_core
lesson_summary
judgment_summary
uncertainty_points
privacy_level
feedback_status
```

同盘去重应依据：

```text
日柱、时柱、月将、旬空、四课、三传、天将、课体
```

若同盘但问题不同，标记为：

```text
question_variant
```

若同盘但起课方式不同，标记为：

```text
method_variant
```

若同盘且同一主题连续追问，标记为：

```text
follow_up_question
```

---

## 10. GitHub 上传注意事项

可以上传：

```text
SKILL.md
README.md
CODEX_TEST_PROMPTS.md
scripts/*.py
resources/templates/
resources/schemas/
resources/books_metadata/
resources/books_raw_md/README.md
resources/books_corrected/README.md
examples/脱敏示例
```

谨慎上传：

```text
resources/books_corrected/*.txt
resources/books_corrected/*.md
```

原因：古籍文本可能有来源、版权、OCR 质量、版本差异问题。若不确定来源，建议只上传目录说明和索引脚本，不上传全文。

不要上传：

```text
memory/casebook.jsonl
memory/feedback_log.jsonl
memory/incoming_cases/*.json
memory_backups/
resources/logs/
scripts/__pycache__/
*.pyc
含真实姓名、截图路径、感情问题、联系方式、出生信息的材料
```

建议 `.gitignore` 至少包含：

```gitignore
memory/casebook.jsonl
memory/feedback_log.jsonl
memory/incoming_cases/*.json
memory_backups/
resources/logs/
__pycache__/
*.pyc
.DS_Store
```

---

## 11. 常见问题

### Q1：为什么新课不能默认参考旧案例？

因为旧案例容易造成“检索记忆污染”：模型会把过去问题的情境、结论、反馈倾向带到新课里。大六壬新课应先立足当前课盘，类案只能作为第二层参考。

### Q2：古籍越多越好吗？

不一定。更重要的是分层：

| 层级 | 用途 |
|---|---|
| 核心规则层 | 课体、发用、空亡、三传、用神 |
| 分类占断层 | 婚姻、财、病、官讼、行人等分类 |
| 案例校验层 | 断案、取象、应期 |
| 补充层 | 歌诀、汇编、术语旁证 |

书越多，越需要 `book_manifest.yaml` 标记来源、质量和用途，否则检索会变得杂乱。

### Q3：OCR 古籍文本能直接用吗？

不建议直接作为强证据。OCR 文本常见问题包括：异体字错识、断句错误、页眉页脚混入、标题错层、繁简混杂。用于正式判断时，应标注“建议对照原文复核”。

### Q4：为什么 `memory/` 在公开版里是空的？

这是为了保护隐私，也为了防止别人安装后被你的个人案例影响。真实案例只应保留在本地，不应进入公开 GitHub 仓库。

### Q5：如何判断 skill 是否又被旧案例污染？

用这个测试：

```text
$daliuren-iterative-divination
按 fresh 模式测试：不要读取历史案例，只检索古籍依据。
检索关键词：婚姻 六合 空亡 初传申 中传亥 末传寅。
最后必须声明是否调用了历史案例。
```

如果回答里出现历史 case_id，或者调用了 `casebook.jsonl`，说明 fresh 隔离失败。

---

## 12. 后续优化方向

建议按优先级优化：

1. **古籍质量分级**：给每本书标记 `core / reference / case / low_confidence`；
2. **检索字段增强**：chunk 中加入书名、卷、篇名、术语标签、占事类型；
3. **输出引用规范**：每条依据固定输出 `book + chunk_id + short_quote + relevance`；
4. **案例脱敏器**：写入案例前自动去除姓名、联系方式、具体住址、截图路径；
5. **反馈分级**：区分“命中、部分命中、反向、无法验证、样本异常”；
6. **类案权重控制**：类案只影响置信度，不允许覆盖 fresh 主判断；
7. **测试集**：保留一组脱敏测试课，检查每次更新后是否仍遵守 fresh 模式。

---

## 13. 最小可用流程

首次安装后，建议按这个顺序测试：

```bash
python scripts/ingest_books.py
python scripts/retrieve_passages.py --book 壬归 --query "三传 发用 用神 空亡 日干 日支" --top-k 3
python scripts/retrieve_for_divination.py --base "婚姻 六合 空亡 初传 申 中传 亥 末传 寅" --top-k 3
python scripts/reset_runtime_memory.py --dry-run
```

然后在 Codex 中测试：

```text
/skills
```

再测试：

```text
$daliuren-iterative-divination
按 fresh 模式解课，不参考历史案例。最后说明是否调用历史案例。
```

---

## 14. 版本说明

当前版本：`codex-ready-cn-readme`

相对前一版主要变化：

- 重写中文 README；
- 强化 Codex 安装说明；
- 明确古籍 Markdown 的放置位置；
- 明确 fresh / literature_only / analogical_case / posthoc_learning 四种模式；
- 增加 GitHub 上传与隐私边界；
- 增加常见问题和测试提示词。

