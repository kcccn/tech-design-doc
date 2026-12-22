# Visual & SVG Style Guide (`tech-design-doc`)

This guide codifies the dual-layer visual system for engineering comprehension
documents:
- **Lightweight Mermaid (`flowchart LR`)** for compact 4–6 node control/state
  flows (Before/After Motivation, Scope boundary, State flow, Fault timeline).
  - Keep horizontal chain depth **<= 4 ranks**, use uniform rounded-rectangle
    nodes (`A["..."]`, avoid diamond `{...}` shapes that clash with flat SVG
    cards), and wrap node text into 2 short lines (6–10 CJK chars per line via
    `\n` inside quoted labels; `render_html.py` auto-converts `\n` to
    `&lt;br/&gt;` for Mermaid v11 `htmlLabels`) so `useMaxWidth: true` never
    shrinks text into tiny unreadable type.
  - For Motivation Figure 1, prefer two stacked `subgraph` tracks (`现有逻辑`
    on top, `设计逻辑` on bottom, each `<= 3–4` ranks) so readers immediately
    see the delta.
  - Keep edge labels short (<= 8 chars), naming **what data/event flows**
    rather than generic transport labels. Match the exact SVG hex tokens
    (`#546f87` edges, `rx=10`, `stroke-width: 1.7px`, `#eef4ff/#ebf9f5/#f2f5f8/#fff6e6/#fff0eb`
    with crisp `#568ad1/#269881/#859cb1/#d49845/#ce7154` strokes).
- **Hand-crafted Precision SVG (`4–8 KB` each)** for primary figures (Class &
  Object Ownership UML, Two-Row E2E Dataflow, Motivation Matrix).
  - Embed via `![alt](./fig.svg)`. `scripts/render_html.py` **inlines local
    `.svg` files directly as scoped `<svg>` DOM elements** (auto-scoping `id`,
    `url(#...)`, `aria-labelledby`, and `<style>` selectors under `#fig-svg-N`)
    so **all SVG text is mouse-selectable and `Ctrl+F` searchable** in HTML.

---

## 1. Unified Low-Saturation Palette

Share these exact hex tokens across Mermaid `classDef`, hand-crafted SVG
`<style>`, and HTML callout/tree styling. Never introduce neon colors, heavy
green sticker pills, muddy orange/amber text in code blocks, or drop shadows.

| Semantic Role | Fill | Stroke | Primary Text / Solid Block | Muted / Secondary | Line Style |
|---|---|---|---|---|---|
| **Native / Upstream Baseline** | `#f0f4f8` / `#f2f5f9` | `#9eb0c1` / `#a4b4c5` | `#152f48` | `#486077` | Solid |
| **Existing Foundation / Entry / Modified** | `#eef4ff` / `#e9f0ff` | `#79a1df` / `#568ad1` | `#2353ab` | `#486077` | Solid |
| **New Control / GR Core / Added** | `#ebf9f5` / `#e6f6f1` | `#60b6a2` / `#269881` | `#006d61` / `#0f766e` | `#075e52` | Solid (receipts: dashed `7 6`, `#087b69`) |
| **Core Changed State / Protocol (SVG Cards)** | `#fff6e6` / `#fff4df` | `#e9b967` / `#d4a858` | `#8c5105` | `#7f470e` | Solid |
| **Planned Extension Placeholder** | `#f6f3fe` | `#8168b2` | `#5b448d` | `#5b448d` | Dashed `6 4` |
| **Revoked / Demoted / Risk** | `#ffede8` / `#fff0eb` | `#d78d74` / `#ce7154` | `#943e23` / `#882f1c` | `#943e23` | Solid |
| **E2E Transition Banner (Dark Anchor)** | `#173852` | None | `#ffffff` | Arrow `#a6c8e0` | Used once between Row 1 and Row 2 |

### HTML Callout & Source File Tree Styling (`render_html.py`)
- **Blockquote / Callout (`> **设计目标**`)**: Soft sky-white `#f6fafe` card,
  `1px solid #d6e4f2`, `4px solid #3b76c4` left bar, translucent white inline
  code chips (`rgba(255, 255, 255, 0.82)`). Never put dark gray code pills on a
  mint-green background.
- **Source File Tree (` ```text ` with `├──` / `└──`)**: Restrained 3-color
  text-only highlighting (no bordered sticker backgrounds!):
  - **Existing / unchanged (`# 既有：`)**: muted slate `#64748b`
  - **Modified existing (`# 修改：`)**: clean cool blue `#2353ab` (bold on filename & `修改` only; rest of comment stays `#64748b`)
  - **Newly added file (`# 新增：`)**: crisp teal `#0f766e` (bold on filename & `新增` only)
  - **Tree branches (`├── └── │`)**: soft `#94a3b8`

---

## 2. SVG Canvas, Typography & Geometry Constants

- **Canvas**: Pure white rounded canvas `width="1240"` (for 3-column UML) or
  `width="1360"` (for E2E / Matrix), `rx="15..18"`, `fill="#ffffff"`. Always
  include `<title>` and `<desc>` with `role="img" aria-labelledby="t d"`.
- **Corner Radii & Strokes**:
  - Canvas `rx="15..18"` -> Primary card `rx="12..15"` -> Inner tile `rx="8..9"`.
  - Card stroke `1.8–2px`; orthogonal connectors `2.2–2.6px` with
    `stroke-linecap="round" stroke-linejoin="round"`.
  - Strictly **orthogonal (horizontal + vertical) paths**; never draw diagonal
    spider-webs or cross-column flying wires.

---

## 3. Preferred SVG Layout Archetypes

1. **Class & Object Ownership UML (`1240 × 592..632`, Primary Choice for Architecture)**
   - **Strictly one direction: Left -> Middle -> Right (3 columns)**, zero
     wrap-around or back-tracking arrows, zero bottom clutter banners.
   - Each card stays ultra-clean: short source filename (`17.5–19px`) + bold
     class name (`23–24px`) + horizontal divider + **2–4 short monospace
     fields/methods (`17–19px`)** (new items highlighted in bold `#006955`).
   - Arrow labels name **what business information or ownership flows**
     (`策略变更`, `持有`, `原生分配`), never generic transport terms (`RPC 转发`).
2. **E2E Two-Row Dataflow (`1360 × 814..840`)**
   - **Row 1**: Rounded blue step badge (`1`, `#2353ab`) + right-aligned summary
     + 4 equal-width stage cards (`width="290"`, `gap="44"`).
   - **Middle Dark Transition Banner**: Full-width `#173852` bar (`height="76..82"`,
     `rx="12"`) with 3 crisp white phrases linked by `#a6c8e0` chevrons.
   - **Row 2**: Rounded teal step badge (`2`, `#006d61`) + 4 stage cards.
   - **Concrete Page / Slot Blocks**: Embed solid dark (`#2353ab` / `#006d61`)
     and pale (`#d7e4f7` / `#cfeee5`) inner tiles showing concrete blocks/slots.
3. **Motivation Matrix (`1360 × 714`)** (optional for multi-driver RFCs)
   - 3 horizontal rows (`01 / 02 / 03`) x 3 columns (`业务特征 -> 管理机理 -> 边界`).

---

## 4. Mandatory Layout Verification (Prevent Overlap & Clipping)

Before finalizing any SVG, always run an automated Python XML + character-width
bounds check:
- Estimate CJK char width `≈ 1.0 × fontSize`, proportional ASCII `≈ 0.52 × fontSize`,
  monospace ASCII `≈ 0.58 × fontSize`.
- Require **`Total overflows: 0`** (every text line at least `8–20px` inside
  its card's right edge) and zero connector-over-text collisions.
- Re-render HTML with `scripts/render_html.py` and verify inline `<svg>`
  scoping (`base64 svg imgs: 0`, `inline fig-svg divs` match SVG count).
