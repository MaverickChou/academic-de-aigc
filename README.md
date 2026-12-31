# Academic De-AIGC (`academic-de-aigc`)

[![CI](https://github.com/MaverickChou/academic-de-aigc/actions/workflows/ci.yml/badge.svg)](https://github.com/MaverickChou/academic-de-aigc/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

**v1.5.0** pairs an academic editing skill with local Python tools for checking citations, comparing revisions and interpreting detector reports. Local checks require only the standard library. Translation is optional and sends text to the selected provider.

[English](#features) | [中文说明](#中文说明)

---

## Features

1. **Local style audit** (`audit`) highlights repetition and formatting issues for review in TXT, Markdown, LaTeX and DOCX.
2. **Editing guidance** distinguishes research papers from reflective coursework and protects evidence during revision.
3. **Optional translation** (`backtranslate`) requires permission to share the text with the selected provider.

   - Supports `--provider auto` (Google NMT with automatic MyMemory fallback), plus official API providers via environment variables: `--provider deepl` (`DEEPL_API_KEY`), `--provider azure` (`AZURE_TRANSLATOR_KEY`, `AZURE_TRANSLATOR_REGION`), and `--provider libre` (`LIBRETRANSLATE_URL`).
4. **Integrity & Semantic Guardrails (`verify`)**:
   - **Hard Gate**: Zero dropped citations, LaTeX refs, numbers, or `--keep` domain terms (exits with code `2` on loss).
   - **Semantic Guardrails**: Checks negation polarity conservation (`not/no/never/insignificant`), content-word TF cosine similarity, and word-count drift (`> 35%` warning).
5. **Format-Preserving DOCX Writeback (`backtranslate` & `docx-apply`)**: Optional `pip install python-docx` enables rewriting `.docx` body paragraphs while preserving headings, fonts, tables, headers, and footers.
6. **Provenance Scrubbing (`scrub`)**: Removes zero-width spaces (`U+200B`), soft hyphens, non-breaking spaces, and smart quotes.

### Eight review modules in v1.5.0

The [review guide](references/manuscript_review.md) directs the editing assistant. The local comparison script supports review with evidence from text changes. No model training, automatic grading or detector access is involved.

| Module | What it does |
|---|---|
| Author voice | Use optional author-approved samples to retain spelling, register and argument style. |
| Meaning | Inspect direction, uncertainty, attribution, units and causal claims. |
| Project knowledge | Link definitions, hypotheses, models and supporting material in a private index. |
| Candidate selection | Compare distinct options with the original. Keep the original on a tie. |
| Paragraph role | Check each passage against its job in the paper. |
| Cross-section review | Trace claims from methods and results through the abstract and conclusion. |
| History | Pair a decision record with a private snapshot and diff for recovery. |
| Discipline | Adapt checks to field and design, including economics, computing and qualitative research. |

Try asking the skill to compare two alternative discussions against the original, verify every claim against the results and list uncertain interpretations without editing any files.

### Compare and document a decision

Run from the skill directory with UTF-8 text files. Use an existing private output directory outside the repository.

```bash
python scripts/review_candidates.py original.txt a.txt b.txt --keep "primary outcome"
python scripts/review_candidates.py original.txt a.txt b.txt --selected 1 --reason "A retains the comparison group" --out ../private/decision.json
```

Index 0 is the original. Each candidate is compared with it. Paragraph numbers start at 1 and use blank lines as separators. Duplicate detection ignores UTF-8 BOM and line ending differences. SHA-256 hashes cover the original bytes. Repeat `--keep` for exact, case-sensitive substring counts. The report includes filenames, changed blocks, optional rationale and English pattern flags. Existing output files are never overwritten. Check every change manually. A missing flag cannot establish equivalent meaning. Keep the source snapshot for recovery. The report alone cannot restore text.

### Compare two excerpts offline

```bash
python scripts/report_scope.py before.txt after.txt --first 62,18,20 --second 65,15,20
```

These illustrative values follow Human, Mixed, AI order. Omit both flags to compare files alone. The script reports normalised hashes, whitespace word counts and whether the displayed results match. It cannot authenticate the service or confirm which text it checked. See [report interpretation](references/detector_evidence.md).

For a private revision diff and lossless text splits, use `python scripts/revision_guard.py before.txt after.txt new-review-folder --limit 2000`. Keep this folder out of source control.

## Installation

Download the [v1.5.0 skill ZIP](https://github.com/MaverickChou/academic-de-aigc/releases/download/v1.5.0/academic-de-aigc-1.5.0.zip) and extract its academic-de-aigc folder under your skills directory, or use Git. Local review tools require Python 3.9+.

```bash
# Codex
git clone --branch v1.5.0 https://github.com/MaverickChou/academic-de-aigc.git ~/.codex/skills/academic-de-aigc

# Antigravity
git clone https://github.com/MaverickChou/academic-de-aigc.git ~/.gemini/config/skills/academic-de-aigc

# Claude Code
git clone https://github.com/MaverickChou/academic-de-aigc.git ~/.claude/skills/academic-de-aigc

# Or via npx skills
npx skills add https://github.com/MaverickChou/academic-de-aigc.git

# Optional: enable format-preserving .docx writeback
pip install python-docx
```

---

## CLI Usage (`scripts/aigc_audit.py`)

```bash
# 1. Heuristic style-signal audit
python scripts/aigc_audit.py audit paper.tex --mode academic
python scripts/aigc_audit.py audit reflection.txt --mode reflective

# 2. Non-AI NMT back-translation (--pivot auto: 'de' for academic, 'zh-CN' for reflective)
# Use ';' in --keep when terms contain commas (e.g., citations or formatted numbers)
python scripts/aigc_audit.py backtranslate revised.txt -o nmt.txt \
  --provider auto --mode academic --pivot auto \
  --keep "China Post;Blau, 1964;9,445;organisational commitment"

# Official DeepL Free/Pro API (recommended for stability)
DEEPL_API_KEY="your-key:fx" python scripts/aigc_audit.py backtranslate revised.txt -o nmt.txt --provider deepl --pivot zh-CN

# Official Azure Translator API
AZURE_TRANSLATOR_KEY="your-key" AZURE_TRANSLATOR_REGION="eastus" \
  python scripts/aigc_audit.py backtranslate revised.txt -o nmt.txt --provider azure --pivot zh-CN

# Format-preserving DOCX back-translation or writeback (requires python-docx)
python scripts/aigc_audit.py backtranslate draft.docx -o nmt.docx --pivot zh-CN --keep "5W1H"
python scripts/aigc_audit.py docx-apply draft.docx revised.txt -o final.docx

# 3. Verify integrity + semantic guardrails
python scripts/aigc_audit.py verify original.txt nmt.txt --mode reflective --keep "5W1H,Order of Precedence"

# 4. Scrub invisible Unicode characters
python scripts/aigc_audit.py scrub nmt.txt -o clean.txt --ascii-punct

# 5. Run unit tests (zero dependencies)
python -m unittest discover -s tests -v
```

---

## Limitations & Technical Background

- [GPTZero research](https://arxiv.org/abs/2602.13042) describes a hierarchical classification system. The [official guide](https://support.gptzero.me/articles/4965048546-how-do-i-interpret-a-gptzero-result) explains how to interpret confidence for a submission. A local style score cannot predict an external result.

- **Unauthenticated NMT Endpoints**: The default `auto` provider uses public NMT endpoints that may rate-limit under heavy batch loads. For production or long theses, set `DEEPL_API_KEY`, `AZURE_TRANSLATOR_KEY`, or self-hosted `LIBRETRANSLATE_URL`.
- **Semantic Verification Scope**: `verify` guards against dropped numbers, citations, protected terms, negation polarity flips, and large lexical/length drift, but human domain review is still required before submission.
- **Academic Integrity**: Use this tool responsibly for stylistic editing and clarity improvement in compliance with your institution's or journal's AI disclosure policies.

---

## 中文说明

**academic-de-aigc v1.5.0** 面向英文学术论文和反思作业，支持本地文风审查、引用及数据核对、修改记录与分段导出。

[八个审校模块](references/manuscript_review.md)涵盖作者风格、语义保真、论文知识库、多稿择优、段落功能、跨章节逻辑、修改历史和学科适配。作者样本可选，知识库按项目整理。默认不保存个人风格档案。

- 用 `python scripts/review_candidates.py 原稿.txt 甲稿.txt 乙稿.txt` 离线比较多个版本。原稿编号为 0。工具标出可能有风险的英文表达变化，由审校者结合证据决定是否保留原句。
- 用 `--selected 1 --reason "保留研究限定条件" --out ../private/decision.json` 记录选择。输出目录需已存在。恢复原稿需要另存的原始文件，JSON 只记录决策和差异位置。
- 使用 `report_scope.py`，可离线比较两份文本及手动录入的三类分数。工具不会调用检测平台。
- 翻译功能会向所选服务发送文本。使用前请确认有权分享材料。

- **可选 DOCX 保留格式回写**：安装 `python-docx` 后支持直接对 `.docx` 保留排版回译或用 `docx-apply` 回写正文。
- **自带零依赖单元测试与 GitHub Actions CI**：`python -m unittest discover -s tests -v`。

## License
[MIT](./LICENSE)
