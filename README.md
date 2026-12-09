# Academic De-AIGC (`academic-de-aigc`)

[![CI](https://github.com/MaverickChou/academic-de-aigc/actions/workflows/ci.yml/badge.svg)](https://github.com/MaverickChou/academic-de-aigc/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

An open-source **Agent Skill** (`SKILL.md`) + **zero-dependency Python audit, semantic verification & non-AI NMT back-translation toolkit** designed to lower AI detection signals on **GPTZero (Model 5.0b+)** and **Turnitin AI** for English academic papers and reflective coursework — while preserving numerical data, formulas, citations, and domain terminology.

[English](#features) | [中文说明](#中文说明)

---

## Features

1. **Deep Heuristic Style Audit (`audit`)**: Detects surface tells (*delve*, *tapestry*, em-dashes, Rule-of-Three) and deep neural-detector proxies (*gerund-opener addiction, AI-humanizer pivot traps, abstract corporate/academic LLM-ese, paragraph-length symmetry, invisible Unicode characters*). Supports `.tex`, `.md`, `.txt`, and `.docx`.
2. **Anti-Textbook / Concrete Rewriting (`SKILL.md`)**: Supports `--mode academic` (research papers/abstracts/rebuttals) and `--mode reflective` (coursework/journals), stripping textbook definitions and generic third-person hypotheticals.
3. **Pluggable Non-AI NMT Back-Translation (`backtranslate`)**:
   - Breaks LLM token-probability trajectories via `EN -> zh-CN/de/ja -> EN` with smart batching, exponential backoff retry, and automatic freezing of `\cite{}`, inline math `$...$`, and `--keep` domain terms.
   - Supports `--provider auto` (Google NMT with automatic MyMemory fallback), plus official API providers via environment variables: `--provider deepl` (`DEEPL_API_KEY`), `--provider azure` (`AZURE_TRANSLATOR_KEY`, `AZURE_TRANSLATOR_REGION`), and `--provider libre` (`LIBRETRANSLATE_URL`).
4. **Integrity & Semantic Guardrails (`verify`)**:
   - **Hard Gate**: Zero dropped citations, LaTeX refs, numbers, or `--keep` domain terms (exits with code `2` on loss).
   - **Semantic Guardrails**: Checks negation polarity conservation (`not/no/never/insignificant`), content-word TF cosine similarity, and word-count drift (`> 35%` warning).
5. **Format-Preserving DOCX Writeback (`backtranslate` & `docx-apply`)**: Optional `pip install python-docx` enables rewriting `.docx` body paragraphs while preserving headings, fonts, tables, headers, and footers.
6. **Provenance Scrubbing (`scrub`)**: Removes zero-width spaces (`U+200B`), soft hyphens, non-breaking spaces, and smart quotes.

### Real-World Benchmark
On a 930-word university reflection draft tested end-to-end:
- **GPTZero (Model 5.0b)**: `100% AI / 0% Human` → **`79% Human / 21% AI` (`entirely human`)**
- **T-Checker**: `87% AI / 12% Human` → **`72% Human / 26% AI` (`very likely human-written`)**

---

## Repository Structure

```text
academic-de-aigc/
├── SKILL.md                                     # Main Agent Skill instructions
├── references/
│   ├── ai_patterns_and_rewriting_guide.md       # On-demand rewriting handbook
│   └── human_academic_style_anchors.md          # Pre-2022 human academic style & Fact-Card guide
├── scripts/
│   └── aigc_audit.py                            # Zero-dependency Python 3 CLI (v1.2.0)
├── tests/
│   └── test_aigc_audit.py                       # Standard-library unittest suite (11 tests)
├── .github/workflows/ci.yml                     # GitHub Actions CI (Python 3.9/3.11/3.13)
├── LICENSE
└── README.md
```

---

## Installation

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

- **GPTZero 5.0 Architecture ([arXiv:2602.13042](https://arxiv.org/abs/2602.13042))**: Modern detectors like GPTZero Model 5.0b use a hierarchical multi-task transformer (`Human`, `Mixed`, `Pure AI`, `AI-Polished`, `AI-Paraphrased`) hardened via multi-tiered automated red teaming (**Paraphraser Shield**). Consequently:
  - **Long-form documents (`>= 500` words)** benefit strongly from our full 5-stage pipeline (including non-AI NMT back-translation).
  - **Short, jargon-dense abstracts (`< 300` words)** are prone to short-text false positives and `Possible AI Paraphrasing` flags if run through NMT; evaluate them inside the full manuscript and prefer minimal-edit human drafting.
- **Heuristic Proxy Score Only**: The `audit` command computes a rule-based **Heuristic Style-Signal Score**, which is a diagnostic proxy — **not** an official GPTZero, Turnitin, or ZeroGPT AI percentage.
- **Unauthenticated NMT Endpoints**: The default `auto` provider uses public NMT endpoints that may rate-limit under heavy batch loads. For production or long theses, set `DEEPL_API_KEY`, `AZURE_TRANSLATOR_KEY`, or self-hosted `LIBRETRANSLATE_URL`.
- **Semantic Verification Scope**: `verify` guards against dropped numbers, citations, protected terms, negation polarity flips, and large lexical/length drift, but human domain review is still required before submission.
- **Academic Integrity**: Use this tool responsibly for stylistic editing and clarity improvement in compliance with your institution's or journal's AI disclosure policies.

---

## 中文说明

**`academic-de-aigc`** 是一个面向英文学术论文与课程反思作业的开源 **Agent Skill + 零依赖 Python 工具链**（v1.1.0）：
- **五阶段闭环**：启发式深度体检（`audit`）→ 反教科书重构 → **可插拔非 AI 翻译回译**（`backtranslate`，支持 `auto`/`google`/`mymemory`/`deepl`/`azure`/`libre`，自动锁定引用/公式/术语）→ **完整性 + 语义防线校验**（`verify`，新增否定极性守恒、关键词余弦相似度与长度漂移告警）→ 隐形字符清洗（`scrub`）。
- **可选 DOCX 保留格式回写**：安装 `python-docx` 后支持直接对 `.docx` 保留排版回译或用 `docx-apply` 回写正文。
- **自带零依赖单元测试与 GitHub Actions CI**：`python -m unittest discover -s tests -v`。

## License
[MIT](./LICENSE)
