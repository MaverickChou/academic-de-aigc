# Academic De-AIGC (`academic-de-aigc`)

[![CI](https://github.com/MaverickChou/academic-de-aigc/actions/workflows/ci.yml/badge.svg)](https://github.com/MaverickChou/academic-de-aigc/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

**v1.3.0** pairs an academic editing skill with local Python tools for checking citations, comparing revisions and interpreting detector reports. Local checks require only the standard library. Translation is optional and sends text to the selected provider.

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

### Compare two excerpts offline

```bash
python scripts/report_scope.py before.txt after.txt --first 62,18,20 --second 65,15,20
```

These illustrative values follow Human, Mixed, AI order. Omit both flags to compare files alone. The script reports normalised hashes, whitespace word counts and whether the displayed results match. It cannot authenticate the service or confirm which text it checked. See [report interpretation](references/detector_evidence.md).

For a private revision diff and lossless text splits, use `python scripts/revision_guard.py before.txt after.txt new-review-folder --limit 2000`. Keep this folder out of source control.

## Installation

For Python 3.9–3.11 use the [compatible v1.3.0 package](https://github.com/MaverickChou/academic-de-aigc/releases/download/v1.3.0/academic-de-aigc-1.3.0-compat.zip) or clone main. The original tag requires Python 3.12+ for the audit CLI.

```bash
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

**academic-de-aigc v1.3.0** 面向英文学术论文和反思作业，支持本地文风审查、引用及数据核对、修改记录与分段导出。

- 新增 `report_scope.py`，可离线比较两份文本及手动录入的三类分数。工具不会调用检测平台。
- 翻译功能会向所选服务发送文本。使用前请确认有权分享材料。

- **可选 DOCX 保留格式回写**：安装 `python-docx` 后支持直接对 `.docx` 保留排版回译或用 `docx-apply` 回写正文。
- **自带零依赖单元测试与 GitHub Actions CI**：`python -m unittest discover -s tests -v`。

## License
[MIT](./LICENSE)
