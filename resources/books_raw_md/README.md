# books_raw_md

把新书的 Markdown 原文放在这里。建议一书一个文件：

```text
resources/books_raw_md/大六壬课经.md
resources/books_raw_md/六壬辨疑.md
resources/books_raw_md/壬占汇选.md
```

原则：
- 保留原始 Markdown，不在这里反复手工改。
- 文件名直接用书名，便于索引后生成 `book_id`。
- 若来自 OCR，先在文件头注明来源、版本、校对程度。
- 后续由 `scripts/ingest_books.py` 与 `resources/books_corrected/` 一起建索引。
