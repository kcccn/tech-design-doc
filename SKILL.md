---
name: tech-design-doc
description: >-
  Write or distill plain-spoken, source-grounded engineering design
  comprehension documents, RFC breakdowns, and PR architecture walkthroughs
  using a five-chapter engineering mental model (Background & Scope, Code
  Structure & Ownership, Concrete E2E Walkthrough, Concurrency & Failure
  Checks, Validation & Discussion) with unified low-saturation Mermaid +
  selectable inline SVG diagrams and one-command standalone HTML export. Use
  when the user asks to organize, distill, or write a technical design doc,
  RFC analysis, or implementation walkthrough.
---

# Technical Design Comprehension Document Workflow

Use this skill to produce plain-spoken, source-verified engineering design
comprehension documents in Markdown, paired with clean Mermaid + selectable
inline SVG visuals and one-command export to standalone HTML.

Follow the user's global language preference (default Simplified Chinese for
user-facing artifacts, keeping code identifiers, file paths, commands, and raw
errors verbatim; follow repository rules for shared repo docs).

## Workflow

1. **Ground in Source Before Writing**
   - Read the RFC/PR description **and** inspect the real code or prototype
     diff (owning classes, exact attribute paths, method names, changed/added
     file status, exact line numbers).
   - Strictly separate **what the repo/RFC explicitly states** from **your own
     inference** — never present an inference as the author's stated rationale.
   - Distinguish merged behavior, prototype behavior, and unverified plans.

2. **Draft Markdown Using the Five-Chapter Engineering Skeleton**
   - Load [resources/template.md](./resources/template.md) when drafting a full
     document.
   - Use **plain engineering headings** (never abstract methodology slogans
     like "定边界与唯一权威" or "破坏性审查"):
     1. **Opening Callout (`> **设计目标**`) + Optional Compact Glossary Table**:
        - Keep `> **设计目标**` on its own heading line followed by **at most 2
          short paragraphs** (2–3 lines each; avoid long dotted paths or
          cramming 3+ topics into one callout).
        - If terms need upfront definitions, place a compact 2-column table
          right below the callout. Never add a "阅读路线" paragraph that
          duplicates the left TOC.
     2. **1. 背景、方案对比与功能范围**:
        - `1.1` concrete current problem + **Figure 1 (Before vs. After
          dual-track Mermaid `subgraph`)** contrasting existing behavior vs.
          proposed behavior side-by-side;
        - `1.2` horizontal capability table — introduce rejected alternatives
          in 1 sentence and explicitly tag headers (`现状` / `备选` / `本提案`);
        - `1.3` concrete counterexamples ("为什么不做 A，也不做 B");
        - `1.4` scope & module responsibility table (what changes, what does
          NOT change, Source of Truth) + compact boundary Mermaid (Figure 2).
     3. **2. 代码结构：对象持有关系与核心实现**:
        - **Primary visual (Figure 3)**: **strictly left-to-right 3-column UML
          class & object ownership SVG** (`1240 × 592..632`, large `17–23px`
          type, 2–4 concise members per card, zero back-tracking wires, zero
          clutter banners). Label arrows with **what information or ownership
          flows** (e.g., `策略变更`, `持有`), not vague transport words (`RPC 转发`).
        - `2.1` **Source file directory tree** (production source files only,
          omit `tests/` unless requested) with a 1-line intro and restrained
          3-color status markers (`# 修改：` cool blue, `# 新增：` teal,
          `# 既有：` neutral slate) + brief mounting/binding note.
        - `2.2` key fields, owning object, and read/write permission table.
        - `2.3` state flow Mermaid (Figure 4) + **1 real core snippet (~10–20
          lines)** with plain branch walkthrough.
     4. **3. 完整运行流程（具体示例）**:
        - Walk through **one concrete worked example** with explicit numbers
          (e.g., `max_users = 2`, concrete indices `[0..99]` vs `[5..104]`,
          exact `ref_cnt` values) paired with a two-row precision SVG (Figure 5).
        - Cover main path (`3.1`) and recovery/secondary path (`3.2`).
     5. **4. 并发安全、已知隐患与边界处理**:
        - Explicitly stress-test 4 failure classes: (a) in-flight interruption
          (Figure 6 + one-line ASCII `ref_cnt`/state trajectory), (b) shared-field
          coupling hazards with concurrent PRs, (c) out-of-order / reset
          fencing (`epoch` / `generation`), (d) over-budget & graceful fallback.
     6. **5. 验证进展与待讨论问题**:
        - Candid verified vs. unverified acceptance matrix + 2–4 sharp,
          actionable open questions.

3. **Apply the Dual-Layer Visual System**
   - Read [references/visual_style_guide.md](./references/visual_style_guide.md)
     before creating diagrams.
   - **Mermaid (`flowchart LR`)**: `<= 4` horizontal ranks, uniform rounded
     rectangles (no diamonds `{...}`), 2 short lines per node (`\n` inside
     quotes; `render_html.py` auto-converts `\n` to `&lt;br/&gt;`).
   - **Hand-crafted Precision SVG**: strict orthogonal wiring, zero crossings,
     automated text-width bounds check (`Total overflows: 0`).
   - Embed SVGs in Markdown via `![alt](./fig.svg)`. `render_html.py` directly
     inlines local `.svg` files as scoped `<svg>` DOM elements so **all SVG
     text is mouse-selectable and `Ctrl+F` searchable** in the browser.

4. **Export & Validate Standalone HTML**
   - Run [scripts/render_html.py](./scripts/render_html.py) (stdlib only):
     ```bash
     python3 ~/.gemini/config/skills/tech-design-doc/scripts/render_html.py \
       input.md -o output.html
     ```
   - Verify: TOC anchor parity, inline `<svg>` count & scoped IDs (`#fig-svg-*`),
     zero literal `\n` inside Mermaid blocks, zero leaked Markdown tokens, and
     zero SVG text overflows.

## Prose Craft Invariants

- **Plain, direct Chinese — zero stacked modifiers or AI jargon**:
  - Never stack 3+ modifiers (ban "单一共享的本地 HBM 目录", "管理面变更零阻塞、零竞态").
  - Cut redundant qualifiers ("一次性或低频" -> "低频") and do not highlight
    prerequisite baseline mechanics as if they were new features.
  - Keep paragraphs to 2–3 short sentences; bridge adjacent paragraphs with
    explicit causal transitions; isolate key takeaway sentences as standalone
    paragraphs when helpful.
- **Exact subjects, zero sloppy personification or literal ambiguity**:
  - Never personify `uid`s as request senders (write "携带 `CacheRequest(op=\"reuse\")` 的受管请求到达", not "热用户发来 reuse"); always include the concrete acting component (e.g., "调度器 `Scheduler` 将会……").
  - Never write "客户端" for an upstream backend service caller — use "请求调用方", and keep upstream/downstream spatial direction accurate.
  - Never write literally false shorthands like "所有用户的物理 KV 页完全相同" — state what is actually shared ("底层 KV block 由同一个 `BlockPool` 统一管理，不拆分显存池").
  - Replace vague words ("历史") with concrete objects ("用户历史前缀的 Prefill KV 页" / "历史 KV 页").
- **Zero invented shorthands**:
  - Match the RFC/codebase's exact terms (`hot` vs `non-hot` 普通用户, never invent "冷页" or "热 reuse"). If a shorthand is needed, define it first in the glossary table.
- **Define every class/component on first mention**:
  - State *what it is* and *which parent object owns it* in the same sentence
    (e.g., "在主引擎进程中，调度器 `Scheduler` 持有一张内存索引表 `CacheIndex`").
- **Source vs. inference boundary**:
  - Explicitly distinguish documented/source facts from your own analysis.
- **Zero duplication across diagram, table, and text**:
  - Diagrams carry structure & flow; tables carry horizontal comparisons; prose
    explains *why*, counterexamples, and edge cases.

## Pre-Delivery Checklist

- [ ] Opening `设计目标` card has a standalone title line and <= 2 short paragraphs.
- [ ] Every class/component is defined on first mention with its owning parent.
- [ ] Every heading is plain engineering Chinese (no abstract methodology labels).
- [ ] Figure 1 contrasts Before (existing) vs. After (proposed) cleanly (`<= 4` ranks).
- [ ] Comparison table explicitly labels `现状` / `备选` / `本提案` roles.
- [ ] Figure 3 is a 3-column left-to-right UML ownership SVG with zero wire crossings,
      semantic arrow labels, and `Total overflows: 0`.
- [ ] Section 2.1 includes a concise production-only source file tree (`蓝=修改 / 青绿=新增 / 灰=既有`, no `tests/` clutter, 1-line intro).
- [ ] Section 3 uses concrete numbers/indices; Section 4 checks in-flight interruption,
      shared-field coupling, reset fencing, and over-budget fallback.
- [ ] Exported HTML uses scoped inline `<svg>` (selectable text), passes TOC parity,
      and has zero leaked Markdown tokens or literal `\n` in Mermaid.
