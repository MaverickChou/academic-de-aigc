# Academic De-AIGC (`academic-de-aigc`)

An open-source **Agent Skill** (`SKILL.md`) + **zero-dependency Python audit & NMT back-translation toolkit** designed to lower AI detection rates on **GPTZero (Model 5.0b+)**, **Turnitin AI**, and **T-Checker** for English academic papers and reflective coursework — while strictly preserving numerical data, formulas, citations, and domain terminology.

[English](#features) | [中文说明](#中文说明)

---

## Why This Skill Exists

Most prompt-only "AI humanizers" only remove surface buzzwords (*delve*, *tapestry*, em-dashes) and still score **90–100% AI** on modern neural detectors like **GPTZero Model 5.0b**.

`academic-de-aigc` solves this with a **5-stage closed-loop workflow**:

1. **Deep Quantitative Audit (`audit`)**: Detects both surface AI tells and deep neural-detector proxies — *gerund-opener addiction (`Working through...`), AI-humanizer pivot traps, abstract corporate/academic LLM-ese, paragraph-length symmetry, Rule-of-Three cadence, and invisible Unicode characters*.
2. **Anti-Textbook / First-Person Concrete Rewriting**: Strips "textbook explainer" definitions, generic third-person hypotheticals, and symmetrical parallel clauses. Supports both `--mode academic` (papers/abstracts/rebuttals) and `--mode reflective` (coursework/journals).
3. **Non-AI NMT Back-Translation (`backtranslate`)**: Passes prose through a non-LLM neural machine translation pivot (`EN -> zh-CN/de/ja -> EN`) to break LLM token-probability trajectories, while **automatically freezing `\cite{}` keys, inline math `$...$`, and custom `--keep` domain terms**.
4. **Minimal Word-Only Post-Edit & Integrity Gate (`verify`)**: Repairs only literal NMT mistranslations (never re-polishing with an LLM) and runs a deterministic verification gate to guarantee **zero dropped citations, refs, or numbers**.
5. **Provenance Scrubbing (`scrub`)**: Removes zero-width spaces (`U+200B`), soft hyphens, and irregular spacing/smart quotes.

### Real-World Test Result
On a 930-word university reflection draft tested end-to-end:
- **GPTZero (Model 5.0b)**: `100% AI / 0% Human` → **`79% Human / 21% AI` (`entirely human`)**
- **T-Checker**: `87% AI / 12% Human` → **`72% Human / 26% AI` (`very likely human-written`)**

---

## Repository Structure

```text
academic-de-aigc/
├── SKILL.md                                     # Main Agent Skill instructions (Antigravity / Claude Code / Cursor / Codex)
├── references/
│   └── ai_patterns_and_rewriting_guide.md       # On-demand rewriting handbook
├── scripts/
│   └── aigc_audit.py                            # Zero-dependency Python 3 CLI (audit / backtranslate / verify / scrub)
├── LICENSE                                      # MIT License
└── README.md
```

---

## Installation

### Antigravity
Clone into your global Antigravity skills directory:
```bash
git clone https://github.com/MaverickChou/academic-de-aigc.git ~/.gemini/config/skills/academic-de-aigc
```

### Claude Code / Cursor / Codex
```bash
# Claude Code
git clone https://github.com/MaverickChou/academic-de-aigc.git ~/.claude/skills/academic-de-aigc

# Or via npx skills
npx skills add https://github.com/MaverickChou/academic-de-aigc.git
```

---

## CLI Usage (`scripts/aigc_audit.py`)

Requires **Python 3.8+** only (zero third-party dependencies). Supports `.tex`, `.md`, `.txt`, and `.docx`.

```bash
# 1. Baseline audit (academic or reflective mode)
python scripts/aigc_audit.py audit paper.tex --mode academic
python scripts/aigc_audit.py audit reflection.txt --mode reflective

# 2. Non-AI NMT back-translation with protected domain terms
python scripts/aigc_audit.py backtranslate revised.txt -o nmt.txt \
  --pivot zh-CN \
  --keep "5W1H,Event Running Order,Order of Precedence"

# 3. Verify zero data/citation loss + Before/After metric delta
python scripts/aigc_audit.py verify original.txt nmt.txt --mode reflective

# 4. Scrub invisible Unicode characters & normalize smart punctuation
python scripts/aigc_audit.py scrub nmt.txt -o clean.txt --ascii-punct
```

---

## 中文说明

**`academic-de-aigc`** 是一个面向英文学术论文与课程反思作业的开源 **Agent Skill + 零依赖 Python 工具链**，专门针对 **GPTZero (Model 5.0b+)**、**Turnitin AI** 等现代神经检测器设计。

### 核心五阶段闭环
1. **深度体检（`audit`）**：不仅检查 `delve`/`tapestry`/破折号/三段排比，还能识别动名词起手泛滥、AI 假短句转折陷阱、抽象商务/学术套话与段落长度对称度；支持 `.tex`、`.md`、`.txt`、`.docx`。
2. **反教科书重构**：区分科研论文（`academic`）与课程反思（`reflective`）两种语体，清除“教科书定义腔”和第三人称泛化假设句。
3. **非 AI 神经机器翻译回译（`backtranslate`）**：内置免 Key 的非大模型 NMT 回译（`英 -> 中/德/日 -> 英`），打破大模型词概率分布，同时**自动锁定 `\cite{}`、公式 `$...$` 和 `--keep` 指定的专业术语**不被翻歪。
4. **最小化逐词校对 + 完整性校验门禁（`verify`）**：只修复回译中个别字面误译（严禁再让大模型整段润色），并自动核对数字、公式、引用零丢失。
5. **隐形字符清洗（`scrub`）**：清理零宽空格（U+200B）与异常标点。

### Academic Integrity Notice
This tool is intended for polishing, stylistic auditing, and improving clarity in scholarly writing. Always follow your institution's or journal's AI disclosure and academic integrity policies.

## License
[MIT](./LICENSE)
