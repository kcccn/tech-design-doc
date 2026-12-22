# tech-design-doc

An agent skill and zero-dependency Markdown-to-HTML renderer for writing plain-spoken, source-grounded engineering design comprehension documents, RFC breakdowns, and PR architecture walkthroughs.

## What's Inside

```text
tech-design-doc/
├── SKILL.md                        # Core workflow, five-chapter mental model, and prose craft invariants
├── references/
│   └── visual_style_guide.md       # Low-saturation palette, 3-column UML SVG layout, and Mermaid rules
├── resources/
│   └── template.md                 # Ready-to-use five-chapter Markdown skeleton
└── scripts/
    └── render_html.py              # Stdlib-only Markdown -> standalone HTML renderer
```

## Key Features

- **Five-Chapter Engineering Skeleton**: Background & Scope → Code Structure & Ownership → Concrete E2E Walkthrough → Concurrency & Failure Checks → Validation & Discussion.
- **Plain-Spoken Prose Guardrails**: Bans stacked modifiers, vague buzzwords, invented shorthands, and ungrounded inferences; requires defining every component with its owning parent on first mention.
- **Dual-Layer Visual System**:
  - Compact `flowchart LR` Mermaid diagrams (`<= 4` ranks, rounded rectangles, automatic `\n` → `<br/>` line wrapping).
  - Hand-crafted flat precision SVGs (strict left-to-right 3-column UML ownership diagrams & two-row E2E dataflows) with automated zero-overflow checks.
- **Standalone HTML Export (`scripts/render_html.py`)**:
  - Pure Python 3 standard library (no third-party packages required).
  - Directly inlines local `.svg` files as scoped `<svg>` DOM elements so **all SVG text is mouse-selectable and `Ctrl+F` searchable**.
  - Auto-generates sticky left TOC with scroll-spy, soft callout cards, Python syntax tinting, and restrained 3-color source directory tree highlighting (`blue = modified`, `teal = added`, `slate = unchanged`).

## Quick Start

### 1. Install as an Agent Skill

Clone into your global or project skills directory:

```bash
# Antigravity / Gemini CLI global skills
git clone https://github.com/kcccn/tech-design-doc.git ~/.gemini/config/skills/tech-design-doc

# Or Claude Code / generic agent skills
git clone https://github.com/kcccn/tech-design-doc.git ~/.claude/skills/tech-design-doc
```

### 2. Render Markdown to Standalone HTML

```bash
python3 scripts/render_html.py path/to/design_doc.md -o path/to/design_doc.html
```

Optional flags:

- `--title "Custom Title"`: Override the HTML `<title>`.
- `--mermaid-js /path/to/mermaid.min.js`: Inline a local Mermaid bundle for 100% offline viewing.
