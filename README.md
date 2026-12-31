# Academic De-AIGC (`academic-de-aigc`)

[![CI](https://github.com/MaverickChou/academic-de-aigc/actions/workflows/ci.yml/badge.svg)](https://github.com/MaverickChou/academic-de-aigc/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

**v1.8.0** pairs an academic editing skill with local Python tools for checking citations, comparing revisions and interpreting detector reports. Local checks require only the standard library. Translation is optional and sends text to the selected provider.

[English](#features) | [中文说明](#中文说明)

---

## New in 1.8.0

[Editorial guide](references/editorial.md) · [v1.8.0 release](https://github.com/MaverickChou/academic-de-aigc/releases/tag/v1.8.0)

Review English TXT exports locally. Run these commands from the repository root.

~~~sh
python scripts/editorial.py draft.txt --genre coursework --term "real income"
python scripts/editorial.py original.txt revised.txt final.txt --genre journal
python -m unittest discover -s tests
~~~

| Area | What changed |
|---|---|
| 1. Genre | Select coursework, journal, literature, thesis, policy or reflection. Automatic hints can return unknown. |
| 2. Structure | Inspect excluded titles, headings, hypotheses, protected blocks, references and possible fragments. |
| 3. Terms | Track recurring terms by source line and flag declines for verification. |
| 4. Arguments | Locate candidate claims, examples, support and alternative explanations. |
| 5. Literature | Inspect cited comparisons and neighbouring studies. |
| 6. Qualifications | Review six kinds of limitation in context. |
| 7. Decisions | Locate choices, rationale cues and source passages. |
| 8. Revision | Compare adjacent drafts and pause to confirm unresolved objectives. |
| 9. Validation | Run offline synthetic regression tests for boundaries, evidence and editing behaviour. |
| 10. Policy | Give scope, evidence, research logic and author preferences priority over style statistics. |

**Migration.** Legacy audit JSON keys remain available. Structure filtering changes counts. Sentence length, lists, punctuation and transitions no longer trigger standalone revision requests. Optional Ollama editing uses adjacent context, skips wrapped blocks and defaults to temperature 0.3. DOCX text replacement checks the editable block count. Review all exclusions and changes before accepting a revision. JSON may contain private passages. These checks cannot establish authorship or predict detector results.

## Revision history introduced in 1.7.0

[Revision history, metrics and report schema](references/history.md) · [Release notes](https://github.com/MaverickChou/academic-de-aigc/releases/tag/v1.7.0)

~~~sh
python scripts/history.py original.txt second.txt final.txt --html review.html --out review.json
python scripts/detector_report.py first.json second.json third.json
~~~

| Review task | What to inspect |
|---|---|
| 1. Provider-specific reports | Preserve ZeroGPT labels separately from GPTZero confidence, Turnitin metrics and T-Checker estimates. |
| 2. Five levels | Navigate from the document and section to a paragraph, sentence and candidate claim. |
| 3. Quality regression | Compare against both the baseline and previous draft for changes in qualifications and supporting evidence. |
| 4. Revision analytics | Compare word sets, five-word overlap, edit distance, TF-IDF and four retention measures. |
| 5. Possible false positives | Inspect provenance and coverage before drawing conclusions. |
| 6. Stability | Separate repeated inputs by hash and matching metadata. Report counts, means, spread and ceiling values. |
| 7. Stop rules | Pause automatic edits on evidence warnings, repeated drafts or score-only requests. |
| 8. Econometrics | Check model wording, uncertainty, mechanisms, scales and identification against actual results. |
| 9. Contribution | Locate prompts for sample choice, measurements, interpretation and limitations. |
| 10. Offline dashboard | Expand versions, read side-by-side changes and inspect the supplied reports. |

**Privacy** — HTML embeds the text of every input. Keep outputs outside source control. Use new output filenames. The CLI makes no detector requests. Pattern matches and comparisons require human interpretation. Existing one- and two-report calls still work, with additional evidence checks.

## Existing offline tools

[Offline review guide and JSON examples](references/offline_review.md) · [Release notes](https://github.com/MaverickChou/academic-de-aigc/releases/tag/v1.7.0)

| Capability | Behaviour |
|---|---|
| Descriptive audit | Removes aggregate and paragraph scores. Shows readability and pattern counts. |
| Meaning checks | Flags changed comparisons, group assignments, citation context, units and claim strength. |
| Detector records | Reads one or more manually transcribed JSON reports, preserving labels. |
| Three-level review | Locates sections, paragraphs and sentence observations in TXT exports. |
| Provenance | Records declared actions with UTC time and hashes of the file and optional preceding record. |
| Author profile | Separates supplied preferences from sample counts and reports missing samples. |
| Evidence quality | Flags uncertain scans, mixed providers, masked labels and inconsistent boundaries. |
| Candidate checks | Counts distinct alternatives and supports an optional minimum. |
| Project knowledge | Checks exact wording in named sections against a user-supplied index. |
| Regression coverage | Tests reversed inequalities, swapped group results and moved citations alongside existing checks. |

~~~sh
python scripts/manuscript.py review paper.txt
python scripts/manuscript.py profile --sample essay.txt
python scripts/manuscript.py record draft.txt --action review --note "Checked Table 1"
python scripts/detector_report.py a.json b.json
python scripts/review_candidates.py original.txt a.txt b.txt --min-distinct 2
~~~

**Migration from 1.5.0.** Audit JSON removes summary.heuristic_signal_score, signal_level, subscores and paragraph heuristic_score. The sentence_length object replaces burstiness. Verify removes delta.heuristic_score and adds delta.semantic_review and manual_review_required. Its exit status still checks protected-token loss. Review contextual warnings even on exit 0. These local checks do not verify authorship or guarantee semantic equivalence.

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

### Eight editorial modules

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

Download the [v1.8.0 skill ZIP](https://github.com/MaverickChou/academic-de-aigc/releases/download/v1.8.0/academic-de-aigc-1.8.0.zip) and extract its academic-de-aigc folder under your skills directory, or use Git. Local review tools require Python 3.9+.

```bash
# Codex
git clone --branch v1.8.0 https://github.com/MaverickChou/academic-de-aigc.git ~/.codex/skills/academic-de-aigc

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
# 1. Descriptive style audit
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

- [GPTZero research](https://arxiv.org/abs/2602.13042) describes a hierarchical classification system. The [official guide](https://support.gptzero.me/articles/4965048546-how-do-i-interpret-a-gptzero-result) explains how to interpret confidence for a submission. Local measurements cannot predict an external result.

- **Unauthenticated NMT Endpoints**: The default `auto` provider uses public NMT endpoints that may rate-limit under heavy batch loads. For production or long theses, set `DEEPL_API_KEY`, `AZURE_TRANSLATOR_KEY`, or self-hosted `LIBRETRANSLATE_URL`.
- **Semantic Verification Scope**: `verify` guards against dropped numbers, citations, protected terms, negation polarity flips, and large lexical/length drift, but human domain review is still required before submission.
- **Academic Integrity**: Use this tool responsibly for stylistic editing and clarity improvement in compliance with your institution's or journal's AI disclosure policies.

---

## 中文说明

**academic-de-aigc v1.8.0** 面向英文学术论文和反思作业，支持本地文风审查、引用及数据核对、修改记录与分段导出。

### v1.8.0 学术论证与编辑验证

[查看编辑指南](references/editorial.md) · [下载 v1.8.0](https://github.com/MaverickChou/academic-de-aigc/releases/download/v1.8.0/academic-de-aigc-1.8.0.zip)

新增文体选择、正文识别、术语追踪、论证分析、文献关系、限定条件、研究决策、多版实质变化、回归验证和统一编辑规则。优先保留原作者准确的学术表达。句长、标点、连接词和三项并列只作描述，不单独触发修改。

~~~sh
python scripts/editorial.py draft.txt --genre coursework --term "real income"
python scripts/editorial.py original.txt revised.txt final.txt
~~~

工具输出包含原文片段的本地 JSON。先核对排除的行和章节，再按原文检查证据、术语与结论。自动匹配只能定位线索，无法判定作者身份或保证检测分数。旧版审计字段保留，统计口径因正文识别更新而变化。Word 回填前需要核对可编辑段落数量和顺序。

### v1.7.0 多版本复核

本版新增平台专属报告解析、五层审校、改写退步检查、多稿统计、误报证据复核、重复检测分析、停止规则、计量经济学专项检查、研究贡献提示与离线仪表盘。

~~~sh
python scripts/history.py 原稿.txt 二稿.txt 终稿.txt --html 审查.html --out 记录.json
~~~

按时间顺序传入文件。仪表盘会嵌入各版正文，请仅保存在私人目录。使用手动转录的检测记录，不自动上传文本。规则只提示可能的问题，无法验证来源真伪、重新估计模型或预测检测得分。[参数与示例](references/history.md)

### 基础审校工具

移除综合预测分，补上语义与引用位置复核、检测记录解析、文档至句子三级检查、真实操作记录、个人偏好与样本统计、报告可比性判断、候选稿去重、论文知识库核对及回归测试。

运行 python scripts/manuscript.py review paper.txt 查看分层结果。可使用 --knowledge facts.json 核对指定章节的术语和数值。detector_report.py 读取手动转录的报告，不向检测平台发送论文。[命令及输入示例](references/offline_review.md)

升级旧版脚本时请注意，JSON 已移除综合分和段落评分，句长字段改为 sentence_length。退出码为零仍需检查语义提示。历史记录仅说明已登记的操作，无法证明作者身份。

[八个基础审校模块](references/manuscript_review.md)涵盖作者风格、语义保真、论文知识库、多稿择优、段落功能、跨章节逻辑、修改历史和学科适配。作者样本可选，知识库按项目整理。默认不保存个人风格档案。

- 用 `python scripts/review_candidates.py 原稿.txt 甲稿.txt 乙稿.txt` 离线比较多个版本。原稿编号为 0。工具标出可能有风险的英文表达变化，由审校者结合证据决定是否保留原句。
- 用 `--selected 1 --reason "保留研究限定条件" --out ../private/decision.json` 记录选择。输出目录需已存在。恢复原稿需要另存的原始文件，JSON 只记录决策和差异位置。
- 使用 `report_scope.py`，可离线比较两份文本及手动录入的三类分数。工具不会调用检测平台。
- 翻译功能会向所选服务发送文本。使用前请确认有权分享材料。

- **可选 DOCX 保留格式回写**：安装 `python-docx` 后支持直接对 `.docx` 保留排版回译或用 `docx-apply` 回写正文。
- **自带零依赖单元测试与 GitHub Actions CI**：`python -m unittest discover -s tests -v`。

## License
[MIT](./LICENSE)
