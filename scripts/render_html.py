#!/usr/bin/env python3
"""Render technical design comprehension Markdown into clean standalone HTML.

Zero third-party Python dependencies (standard library only).
Supports:
  - H1-H4 headings with stable anchors and collapsible left sidebar TOC
  - Styled callout cards for blockquotes
  - GFM tables (including escaped pipes) with clean visual hierarchy
  - Fenced code blocks (lightweight Python syntax tinting) and Mermaid cards
  - Figure captions ("图 N ...") paired seamlessly with diagrams
  - Print-friendly @media print layout for browser-to-PDF export
"""

from __future__ import annotations

import argparse
import base64
import html
import re
from pathlib import Path

MERMAID_CDN = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs"

CSS = """\
:root {
  --bg: #ffffff;
  --surface: #f7f9fc;
  --surface-alt: #f2f5f8;
  --border: #dfe6ee;
  --border-strong: #c8d4e0;
  --text: #1f2937;
  --text-muted: #52637a;
  --heading: #102a43;
  --accent: #2667b0;
  --accent-soft: #eef4ff;
  --teal: #1d8a73;
  --teal-soft: #ebf9f5;
  --code-bg: #f6f8fa;
  --sidebar-w: 272px;
}

* { box-sizing: border-box; }

html {
  scroll-behavior: smooth;
  font-size: 15.5px;
}

body {
  margin: 0;
  color: var(--text);
  background: var(--bg);
  font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB",
    "Microsoft YaHei", "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  line-height: 1.72;
  -webkit-font-smoothing: antialiased;
}

.layout {
  display: flex;
  min-height: 100vh;
}

/* Sidebar TOC */
.toc-sidebar {
  position: fixed;
  top: 0;
  left: 0;
  width: var(--sidebar-w);
  height: 100vh;
  overflow-y: auto;
  padding: 24px 18px 32px;
  background: var(--surface);
  border-right: 1px solid var(--border);
  font-size: 0.86rem;
}

.toc-title {
  font-size: 0.78rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--text-muted);
  margin: 0 0 14px;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--border);
}

.toc-list {
  list-style: none;
  margin: 0;
  padding: 0;
}

.toc-list li {
  margin: 3px 0;
}

.toc-list a {
  display: block;
  padding: 4px 8px;
  border-radius: 6px;
  color: var(--text-muted);
  text-decoration: none;
  line-height: 1.4;
  transition: background 0.15s ease, color 0.15s ease;
}

.toc-list a:hover {
  background: #eaf0f7;
  color: var(--heading);
}

.toc-list a.active {
  background: var(--accent-soft);
  color: var(--accent);
  font-weight: 600;
}

.toc-h2 { margin-top: 8px; font-weight: 600; }
.toc-h3 { padding-left: 14px; font-size: 0.82rem; }
.toc-h4 { padding-left: 26px; font-size: 0.79rem; }

/* Main Content */
.content-wrap {
  margin-left: var(--sidebar-w);
  flex: 1;
  min-width: 0;
  padding: 40px 48px 80px;
}

article {
  max-width: 900px;
  margin: 0 auto;
}

h1, h2, h3, h4 {
  color: var(--heading);
  font-weight: 700;
  line-height: 1.32;
  scroll-margin-top: 20px;
}

h1 {
  font-size: 1.95rem;
  margin: 0 0 20px;
  padding-bottom: 14px;
  border-bottom: 2px solid var(--border);
  letter-spacing: -0.01em;
}

h2 {
  font-size: 1.38rem;
  margin: 38px 0 14px;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--border);
}

h3 {
  font-size: 1.12rem;
  margin: 26px 0 10px;
}

h4 {
  font-size: 0.98rem;
  margin: 20px 0 8px;
  color: #243b53;
}

p {
  margin: 10px 0 14px;
}

a {
  color: var(--accent);
  text-decoration: none;
}
a:hover { text-decoration: underline; }

strong {
  color: #102a43;
  font-weight: 650;
}

ul, ol {
  margin: 10px 0 16px;
  padding-left: 1.45em;
}

li {
  margin: 6px 0;
}

hr {
  border: 0;
  border-top: 1px solid var(--border);
  margin: 28px 0;
}

/* Callout / Blockquote */
blockquote {
  margin: 18px 0 22px;
  padding: 16px 20px;
  background: #f6fafe;
  border: 1px solid #d6e4f2;
  border-left: 4px solid #3b76c4;
  border-radius: 8px;
  color: #1e3a56;
  font-size: 0.95rem;
  line-height: 1.78;
}

blockquote p {
  margin: 7px 0;
}

blockquote p:first-child {
  margin-top: 0;
}

blockquote p:last-child {
  margin-bottom: 0;
}

blockquote strong {
  color: #123357;
}

blockquote code {
  background: rgba(255, 255, 255, 0.82);
  border: 1px solid #d2e0ee;
  color: #164070;
}

/* Inline code & Code blocks */
code {
  font-family: "JetBrains Mono", "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace;
  font-size: 0.87em;
  background: var(--code-bg);
  border: 1px solid #e6ecf2;
  border-radius: 4px;
  padding: 1px 5px;
  color: #1c3d5a;
}

.code-block {
  position: relative;
  margin: 16px 0 20px;
  background: var(--code-bg);
  border: 1px solid var(--border);
  border-radius: 8px;
  overflow: hidden;
}

.code-lang {
  position: absolute;
  top: 6px;
  right: 10px;
  font-size: 0.72rem;
  font-family: "JetBrains Mono", Consolas, monospace;
  text-transform: uppercase;
  color: var(--text-muted);
  letter-spacing: 0.05em;
  user-select: none;
}

.code-block pre {
  margin: 0;
  padding: 16px 18px;
  overflow-x: auto;
  font-size: 0.85rem;
  line-height: 1.58;
}

.code-block code {
  background: transparent;
  border: 0;
  padding: 0;
  font-size: inherit;
  color: #1f2937;
}

.tok-kw { color: #1d4ed8; font-weight: 600; }
.tok-str { color: #0f766e; }
.tok-cmt { color: #64748b; font-style: italic; }
.tree-branch { color: #94a3b8; user-select: none; }
.tree-root { color: #102a43; font-weight: 700; }
.tree-node { color: #64748b; font-weight: 500; }
.tree-mod { color: #2353ab; font-weight: 600; }
.tree-add { color: #0f766e; font-weight: 600; }
.tree-cmt { color: #64748b; }
.tree-mark-mod { color: #2353ab; font-weight: 600; }
.tree-mark-add { color: #0f766e; font-weight: 600; }

/* Tables */
.table-wrap {
  margin: 16px 0 22px;
  overflow-x: auto;
  border: 1px solid var(--border);
  border-radius: 8px;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
  line-height: 1.55;
}

thead th {
  background: var(--surface);
  color: var(--heading);
  font-weight: 650;
  text-align: left;
  padding: 10px 13px;
  border-bottom: 1.5px solid var(--border-strong);
  white-space: nowrap;
}

tbody td {
  padding: 9px 13px;
  border-top: 1px solid var(--border);
  vertical-align: top;
}

tbody tr:nth-child(even) {
  background: #fafcff;
}

/* Figure captions & Mermaid */
.fig-caption {
  margin: 22px 0 8px;
  font-size: 0.88rem;
  font-weight: 650;
  color: var(--text-muted);
  display: flex;
  align-items: center;
  gap: 8px;
}

.fig-caption::before {
  content: "";
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 2px;
  background: var(--accent);
}

.mermaid-card {
  margin: 8px 0 22px;
  padding: 20px 18px;
  background: #fbfdff;
  border: 1px solid var(--border);
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(16, 42, 67, 0.04);
  overflow-x: auto;
  text-align: center;
}

.mermaid-card .mermaid {
  display: flex;
  justify-content: center;
  font-family: inherit;
}

.mermaid-card svg {
  max-width: 100%;
  height: auto !important;
}

.mermaid-card svg .node rect,
.mermaid-card svg .node polygon {
  rx: 10px;
  ry: 10px;
  stroke-width: 1.7px !important;
}

.mermaid-card svg .cluster rect {
  rx: 12px;
  ry: 12px;
}

.mermaid-card svg .cluster-label {
  font-size: 14px !important;
  font-weight: 700 !important;
}

.mermaid-card svg .nodeLabel {
  line-height: 1.42 !important;
}

.mermaid-card svg .edgeLabel {
  font-size: 13px !important;
  color: #486077 !important;
}

.mermaid-card svg .edgeLabel rect,
.mermaid-card svg .labelBkg {
  background-color: #fbfdff !important;
  fill: #fbfdff !important;
  opacity: 0.96 !important;
}

.mermaid-card svg .edgePath .path,
.mermaid-card svg .flowchart-link {
  stroke: #546f87 !important;
  stroke-width: 1.8px !important;
}

.mermaid-card svg marker path {
  fill: #546f87 !important;
  stroke: #546f87 !important;
}

.mermaid-fallback {
  text-align: left;
  font-family: "JetBrains Mono", Consolas, monospace;
  font-size: 0.82rem;
  white-space: pre;
  color: var(--text-muted);
}

.figure-card {
  margin: 8px 0 22px;
  padding: 12px;
  background: #ffffff;
  border: 1px solid var(--border);
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(16, 42, 67, 0.04);
  text-align: center;
}

.figure-card img,
.figure-card svg {
  display: block;
  max-width: 100%;
  height: auto;
  margin: 0 auto;
  border-radius: 8px;
}

.figure-card svg {
  width: 100%;
}

/* Responsive */
@media (max-width: 980px) {
  .toc-sidebar { display: none; }
  .content-wrap { margin-left: 0; padding: 24px 20px 60px; }
}

@media print {
  .toc-sidebar { display: none; }
  .content-wrap { margin-left: 0; padding: 0; }
  article { max-width: 100%; }
  .mermaid-card, .figure-card, .table-wrap, .code-block, blockquote {
    break-inside: avoid;
    box-shadow: none;
  }
}
"""

PY_KEYWORDS = (
    "def|class|return|if|elif|else|for|in|while|try|except|finally|with|as|import|from|"
    "and|or|not|is|None|True|False|continue|break|pass|raise|assert|yield|lambda"
)
PY_TOKEN_RE = re.compile(
    r'(?P<cmt>#[^\n]*)|(?P<str>"[^"\n]*"|\'[^\'\n]*\')|(?P<kw>\b(?:' + PY_KEYWORDS + r')\b)'
)


def highlight_python(code: str) -> str:
    escaped = html.escape(code)

    def repl(match: re.Match[str]) -> str:
        if match.group("cmt"):
            return f'<span class="tok-cmt">{match.group("cmt")}</span>'
        if match.group("str"):
            return f'<span class="tok-str">{match.group("str")}</span>'
        return f'<span class="tok-kw">{match.group("kw")}</span>'

    return PY_TOKEN_RE.sub(repl, escaped)


def highlight_tree(code: str) -> str:
    rendered_lines: list[str] = []
    for raw in code.splitlines():
        m = re.match(r"^(?P<br>[│├└─\s]*)(?P<node>[^#]*?)(?P<pad>\s*)(?P<cmt>#.*)?$", raw)
        if not m:
            rendered_lines.append(html.escape(raw))
            continue
        br = html.escape(m.group("br") or "")
        node = html.escape(m.group("node") or "")
        pad = m.group("pad") or ""
        cmt_raw = m.group("cmt") or ""
        is_add = bool(re.match(r"^#\s*新增", cmt_raw))
        is_mod = bool(re.match(r"^#\s*修改", cmt_raw))

        parts: list[str] = []
        if br:
            parts.append(f'<span class="tree-branch">{br}</span>')
        if node:
            if is_add:
                cls = "tree-add"
            elif is_mod:
                cls = "tree-mod"
            elif not br and not node.startswith("."):
                cls = "tree-root"
            else:
                cls = "tree-node"
            parts.append(f'<span class="{cls}">{node}</span>')
        parts.append(pad)
        if cmt_raw:
            cmt_esc = html.escape(cmt_raw)
            if is_add:
                cmt_esc = re.sub(
                    r"^(#\s*)(新增)",
                    r'\1<span class="tree-mark-add">\2</span>',
                    cmt_esc,
                )
            elif is_mod:
                cmt_esc = re.sub(
                    r"^(#\s*)(修改)",
                    r'\1<span class="tree-mark-mod">\2</span>',
                    cmt_esc,
                )
            parts.append(f'<span class="tree-cmt">{cmt_esc}</span>')
        rendered_lines.append("".join(parts))
    return "\n".join(rendered_lines)


def slugify(text: str, seen: dict[str, int]) -> str:
    clean = re.sub(r"[`*_~\[\]()]", "", text).strip().lower()
    slug = re.sub(r"[^\w\u4e00-\u9fff-]+", "-", clean).strip("-") or "section"
    count = seen.get(slug, 0)
    seen[slug] = count + 1
    return f"{slug}-{count}" if count else slug


def render_inline(text: str) -> str:
    # Extract inline code spans first so inner markdown characters stay literal.
    code_slots: list[str] = []

    def stash_code(match: re.Match[str]) -> str:
        code_slots.append(f"<code>{html.escape(match.group(1))}</code>")
        return f"\x00CODE{len(code_slots) - 1}\x00"

    text = re.sub(r"`([^`]+)`", stash_code, text)
    text = html.escape(text)
    # Links [label](url)
    text = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>',
        text,
    )
    # Bold then italic
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)

    for idx, snippet in enumerate(code_slots):
        text = text.replace(f"\x00CODE{idx}\x00", snippet)
    return text


def split_table_row(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|") and not stripped.endswith(r"\|"):
        stripped = stripped[:-1]
    cells = re.split(r"(?<!\\)\|", stripped)
    return [cell.replace(r"\|", "|").strip() for cell in cells]


def is_table_sep(line: str) -> bool:
    stripped = line.strip()
    if "|" not in stripped:
        return False
    cells = split_table_row(stripped)
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", c) for c in cells)


def parse_alignments(sep_line: str) -> list[str]:
    aligns = []
    for cell in split_table_row(sep_line):
        if cell.startswith(":") and cell.endswith(":"):
            aligns.append("center")
        elif cell.endswith(":"):
            aligns.append("right")
        else:
            aligns.append("left")
    return aligns


def inline_image_src(raw_src: str, base_dir: Path | None) -> str:
    if raw_src.startswith(("http://", "https://", "data:")):
        return raw_src
    src_path = Path(raw_src)
    if not src_path.is_absolute() and base_dir is not None:
        src_path = (base_dir / src_path).resolve()
    if not src_path.is_file():
        return raw_src
    ext = src_path.suffix.lower()
    mime_map = {
        ".svg": "image/svg+xml;charset=utf-8",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
    }
    mime = mime_map.get(ext)
    if mime is None:
        return raw_src
    encoded = base64.b64encode(src_path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def inline_svg_markup(raw_src: str, base_dir: Path | None, fig_idx: int) -> str | None:
    if raw_src.startswith(("http://", "https://", "data:")):
        return None
    src_path = Path(raw_src)
    if not src_path.is_absolute() and base_dir is not None:
        src_path = (base_dir / src_path).resolve()
    if not src_path.is_file() or src_path.suffix.lower() != ".svg":
        return None
    svg_text = src_path.read_text(encoding="utf-8").strip()
    svg_text = re.sub(r"<\?xml[^>]*\?>\s*", "", svg_text)
    svg_text = re.sub(r"<!DOCTYPE[^>]*>\s*", "", svg_text)

    wrapper_id = f"fig-svg-{fig_idx}"
    id_prefix = f"svg{fig_idx}-"

    # Scope internal IDs so markers/titles never collide across multiple SVGs.
    ids = sorted(set(re.findall(r'\bid="([^"]+)"', svg_text)), key=len, reverse=True)
    for oid in ids:
        nid = f"{id_prefix}{oid}"
        svg_text = svg_text.replace(f'id="{oid}"', f'id="{nid}"')
        svg_text = svg_text.replace(f"url(#{oid})", f"url(#{nid})")
        svg_text = svg_text.replace(f'href="#{oid}"', f'href="#{nid}"')

    def scope_aria(match: re.Match[str]) -> str:
        tokens = match.group(1).split()
        mapped = [f"{id_prefix}{tok}" if tok in ids else tok for tok in tokens]
        return f'aria-labelledby="{" ".join(mapped)}"'

    svg_text = re.sub(r'aria-labelledby="([^"]+)"', scope_aria, svg_text)

    # Scope <style> rules inside the SVG to #fig-svg-{fig_idx} so styles never leak.
    def scope_style_block(match: re.Match[str]) -> str:
        css_body = match.group(1)

        def prefix_rule(rm: re.Match[str]) -> str:
            sel = rm.group(1).strip()
            body = rm.group(2)
            if not sel or sel.startswith("@"):
                return rm.group(0)
            scoped = ", ".join(f"#{wrapper_id} {part.strip()}" for part in sel.split(",") if part.strip())
            return f"{scoped} {{{body}}}"

        scoped_css = re.sub(r"([^{}]+)\{([^{}]*)\}", prefix_rule, css_body)
        return f"<style>{scoped_css}</style>"

    svg_text = re.sub(r"<style[^>]*>(.*?)</style>", scope_style_block, svg_text, flags=re.S)
    return f'<div class="figure-card" id="{wrapper_id}">{svg_text}</div>'


def parse_markdown(
    md_text: str, *, base_dir: Path | None = None
) -> tuple[str, str, list[tuple[int, str, str]]]:
    lines = md_text.splitlines()
    out: list[str] = []
    toc: list[tuple[int, str, str]] = []
    seen_slugs: dict[str, int] = {}
    doc_title = ""
    svg_counter = 0
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Horizontal rule
        if re.fullmatch(r"[-*_]{3,}", stripped):
            out.append("<hr>")
            i += 1
            continue

        # Fenced code block (``` or ````)
        fence_match = re.match(r"^(`{3,})(\S*)\s*$", stripped)
        if fence_match:
            fence = fence_match.group(1)
            lang = fence_match.group(2).lower()
            i += 1
            buf: list[str] = []
            while i < n and not lines[i].strip().startswith(fence):
                buf.append(lines[i])
                i += 1
            i += 1  # consume closing fence
            code = "\n".join(buf)
            if lang == "mermaid":
                mermaid_src = html.escape(code).replace("\\n", "&lt;br/&gt;")
                out.append(
                    '<div class="mermaid-card">'
                    f'<div class="mermaid">{mermaid_src}</div>'
                    "</div>"
                )
            else:
                if lang in ("python", "py"):
                    body = highlight_python(code)
                elif lang == "tree" or (
                    lang in ("", "text", "txt") and any(ch in code for ch in ("├──", "└──"))
                ):
                    body = highlight_tree(code)
                else:
                    body = html.escape(code)
                badge = f'<span class="code-lang">{html.escape(lang)}</span>' if lang else ""
                out.append(f'<div class="code-block">{badge}<pre><code>{body}</code></pre></div>')
            continue

        # Heading
        h_match = re.match(r"^(#{1,4})\s+(.+)$", line)
        if h_match:
            level = len(h_match.group(1))
            raw_text = h_match.group(2).strip()
            if level == 1 and not doc_title:
                doc_title = raw_text
            anchor = slugify(raw_text, seen_slugs)
            if level >= 2:
                toc.append((level, raw_text, anchor))
            out.append(f'<h{level} id="{anchor}">{render_inline(raw_text)}</h{level}>')
            i += 1
            continue

        # Standalone image ![alt](src) -> inline selectable <svg> for .svg, base64 <img> for raster
        img_match = re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", stripped)
        if img_match:
            alt_text = html.escape(img_match.group(1))
            raw_src = img_match.group(2).strip()
            inlined_svg = inline_svg_markup(raw_src, base_dir, svg_counter + 1)
            if inlined_svg is not None:
                svg_counter += 1
                out.append(inlined_svg)
            else:
                src_val = inline_image_src(raw_src, base_dir)
                out.append(
                    f'<div class="figure-card"><img src="{html.escape(src_val)}" alt="{alt_text}"></div>'
                )
            i += 1
            continue

        # Blockquote / Callout
        if stripped.startswith(">"):
            q_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                q_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            paras = [p.strip() for p in "\n".join(q_lines).split("\n\n") if p.strip()]
            inner = "".join(f"<p>{render_inline(' '.join(p.splitlines()))}</p>" for p in paras)
            out.append(f"<blockquote>{inner}</blockquote>")
            continue

        # GFM Table
        if "|" in line and i + 1 < n and is_table_sep(lines[i + 1]):
            headers = split_table_row(line)
            aligns = parse_alignments(lines[i + 1])
            i += 2
            rows: list[list[str]] = []
            while i < n and lines[i].strip() and "|" in lines[i]:
                rows.append(split_table_row(lines[i]))
                i += 1
            th_html = "".join(
                f'<th style="text-align:{aligns[c] if c < len(aligns) else "left"}">'
                f"{render_inline(h)}</th>"
                for c, h in enumerate(headers)
            )
            tr_html_list = []
            for row in rows:
                tds = "".join(
                    f'<td style="text-align:{aligns[c] if c < len(aligns) else "left"}">'
                    f"{render_inline(row[c] if c < len(row) else '')}</td>"
                    for c in range(len(headers))
                )
                tr_html_list.append(f"<tr>{tds}</tr>")
            out.append(
                '<div class="table-wrap"><table>'
                f"<thead><tr>{th_html}</tr></thead>"
                f"<tbody>{''.join(tr_html_list)}</tbody>"
                "</table></div>"
            )
            continue

        # Unordered or Ordered List
        ul_match = re.match(r"^[-*]\s+(.+)$", stripped)
        ol_match = re.match(r"^\d+\.\s+(.+)$", stripped)
        if ul_match or ol_match:
            tag = "ul" if ul_match else "ol"
            pat = r"^[-*]\s+(.+)$" if ul_match else r"^\d+\.\s+(.+)$"
            items: list[str] = []
            while i < n:
                cur = lines[i].strip()
                m = re.match(pat, cur)
                if m:
                    items.append(m.group(1))
                    i += 1
                elif cur and lines[i].startswith(("  ", "\t")) and items:
                    items[-1] += " " + cur
                    i += 1
                else:
                    break
            li_html = "".join(f"<li>{render_inline(it)}</li>" for it in items)
            out.append(f"<{tag}>{li_html}</{tag}>")
            continue

        # Paragraph (with automatic figure caption detection)
        p_lines: list[str] = [stripped]
        i += 1
        while i < n:
            nxt = lines[i]
            ns = nxt.strip()
            if (
                not ns
                or ns.startswith(("#", ">", "```", "~~~"))
                or re.match(r"^[-*]\s+", ns)
                or re.match(r"^\d+\.\s+", ns)
                or re.fullmatch(r"[-*_]{3,}", ns)
                or ("|" in nxt and i + 1 < n and is_table_sep(lines[i + 1]))
            ):
                break
            p_lines.append(ns)
            i += 1
        para = " ".join(p_lines)
        if re.match(r"^图\s*\d+[A-Za-z]?[\s　]", para):
            out.append(f'<p class="fig-caption">{render_inline(para)}</p>')
        else:
            out.append(f"<p>{render_inline(para)}</p>")

    return doc_title or "Technical Design Document", "\n".join(out), toc


def build_html(
    md_text: str,
    *,
    title_override: str | None = None,
    mermaid_js_path: Path | None = None,
    base_dir: Path | None = None,
) -> str:
    auto_title, body_html, toc = parse_markdown(md_text, base_dir=base_dir)
    title = title_override or auto_title

    toc_items = "\n".join(
        f'<li class="toc-h{lvl}"><a href="#{anchor}">{html.escape(text)}</a></li>'
        for lvl, text, anchor in toc
    )

    mermaid_init_cfg = """\
{
      startOnLoad: false,
      securityLevel: 'loose',
      theme: 'base',
      themeVariables: {
        fontFamily: '-apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", "Segoe UI", sans-serif',
        fontSize: '15px',
        textColor: '#152f48',
        lineColor: '#546f87',
        edgeLabelBackground: '#fbfdff',
        primaryColor: '#eef4ff',
        primaryBorderColor: '#568ad1',
        primaryTextColor: '#173d78'
      },
      flowchart: {
        curve: 'basis',
        useMaxWidth: true,
        htmlLabels: true,
        nodeSpacing: 28,
        rankSpacing: 40,
        padding: 16
      }
    }"""

    if mermaid_js_path is not None:
        js_code = mermaid_js_path.read_text(encoding="utf-8")
        mermaid_script = (
            f"<script>{js_code}</script>\n"
            f"<script>mermaid.initialize({mermaid_init_cfg});"
            "mermaid.run({ querySelector: '.mermaid' });</script>"
        )
    else:
        mermaid_script = f"""\
<script type="module">
  try {{
    const {{ default: mermaid }} = await import('{MERMAID_CDN}');
    mermaid.initialize({mermaid_init_cfg});
    await mermaid.run({{ querySelector: '.mermaid' }});
  }} catch (err) {{
    document.querySelectorAll('.mermaid').forEach((el) => {{
      el.classList.add('mermaid-fallback');
    }});
  }}
</script>"""

    scroll_spy = """\
<script>
  const links = Array.from(document.querySelectorAll('.toc-list a'));
  const targets = links.map((a) => document.getElementById(a.getAttribute('href').slice(1))).filter(Boolean);
  if (targets.length) {
    const update = () => {
      let active = targets[0];
      for (const el of targets) {
        if (el.getBoundingClientRect().top <= 120) active = el;
      }
      links.forEach((a) => a.classList.toggle('active', a.getAttribute('href') === '#' + active.id));
    };
    window.addEventListener('scroll', update, { passive: true });
    update();
  }
</script>"""

    return f"""\
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)}</title>
  <style>
{CSS}
  </style>
</head>
<body>
  <div class="layout">
    <aside class="toc-sidebar" aria-label="Table of contents">
      <div class="toc-title">目录 · Contents</div>
      <ul class="toc-list">
{toc_items}
      </ul>
    </aside>
    <main class="content-wrap">
      <article>
{body_html}
      </article>
    </main>
  </div>
{mermaid_script}
{scroll_spy}
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Render tech-design-doc Markdown to HTML.")
    parser.add_argument("input", type=Path, help="Input Markdown file")
    parser.add_argument("-o", "--output", type=Path, help="Output HTML path (default: <input>.html)")
    parser.add_argument("--title", default=None, help="Optional HTML <title> override")
    parser.add_argument(
        "--mermaid-js",
        type=Path,
        default=None,
        help="Optional local mermaid.min.js path to inline for offline viewing",
    )
    args = parser.parse_args()

    out_path = args.output or args.input.with_suffix(".html")
    md_text = args.input.read_text(encoding="utf-8")
    rendered = build_html(
        md_text,
        title_override=args.title,
        mermaid_js_path=args.mermaid_js,
        base_dir=args.input.parent,
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(rendered, encoding="utf-8")
    print(f"Rendered {args.input} -> {out_path} ({len(rendered):,} bytes)")


if __name__ == "__main__":
    main()
