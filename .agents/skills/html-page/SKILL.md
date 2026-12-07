---
name: html-page
description: "Apply whenever a skill or task produces an HTML page: a report, diagram, dashboard, or artifact. One template, one set of rules, and one delivery rule for every page."
disable-model-invocation: true
---

# HTML Page

Every HTML page starts from [`templates/page-body.html`](templates/page-body.html): the Drafting look. A page is a sheet of vellum taped to a desk, with pencil-gray sans text, condensed capitals for headings and labels, thin blue construction lines that run past the corners of figures and quotes, red markup accents, and a corner toggle between Vellum (light, the default) and Lightbox (dark). Skills decide what goes on the page. This skill decides how the page is built and how it reaches the user. A calling skill says "build and deliver it per html-page" and never picks the target itself.

## Pick the target

Take the first rule that matches:

1. The user asked to publish or share the page, or asked for a claude.ai link: `artifact`.
2. The harness has a tool that renders HTML in the conversation, such as T3 Code's `html_render`: `inline`.
3. Otherwise: `local`.

If an inline render or an artifact publish fails, rebuild with `--target local`, deliver the local page, and tell the user why the first target failed.

## Build

1. Write the page's body-level HTML to a content file outside any repository: a `<style>` block for page-specific CSS, the markup, and any inline `<script>`. No `<!doctype>`, `<html>`, `<head>`, or `<body>`. The build script rejects content that has them.
2. Assemble it with [`scripts/build_page.py`](scripts/build_page.py), resolved against this skill's directory:

   ```bash
   build_page.py content.html --target local|inline|artifact --title "<title>"
   ```

   The script writes `<temp dir>/<slug>-<YYYYmmdd-HHMMSS>.html` and prints only its absolute path. Pass an output path as the second argument to choose the file. The script refuses a path inside a git work tree. Every page starts with a `<!-- html-page-target: X -->` line.

   - `local` is a standalone document with the light/dark toggle.
   - `inline` is a standalone document with a transparent background, no margin, padding, column width, or toggle. Its tokens read the host's theme variables (`--foreground`, `--muted-foreground`, `--primary`, `--chart-1`, and so on) and fall back to the Vellum colors. Construction lines overshoot only up and down, because the host frame has no side gutter.
   - `artifact` is a body fragment. The Artifact tool supplies the document shell.

3. Check the render as **Check it renders** describes below, then deliver the page.

## Deliver

- **local.** Open the file with `open` on macOS, `xdg-open` on Linux, or `start` on Windows, and give the user its absolute path.
- **inline.** Pass the built file's HTML to the harness's renderer. In T3 Code, call `html_preview` with the HTML, then `html_render` with the `contentHeight` that `html_preview` reports.
- **artifact.** Read and follow [**claude-artifact**](../claude-artifact/SKILL.md) to publish the fragment, and give the user the URL.

Never write pages into a repository.

## Rules

- **Self-contained.** No CDNs, remote scripts, fonts, stylesheets, or images. Claude artifacts block them, and a page must render the same offline. That rules out Tailwind, Mermaid, and chart libraries.
- **Use the template's tokens.** Color comes from the `:root` custom properties: `--bg`, `--fg`, `--heading`, `--muted`, `--surface`, `--border`, `--border-strong`, `--accent`, `--link`, `--code-bg`, and the status colors `--ok`, `--warn`, and `--danger`. Fonts come from `--bodyfont`, `--labelfont` (condensed capitals for headings and labels), and `--monofont`. Construction lines use `--construct`. Never hardcode a color in markup.
- **Use `--cat-1` to `--cat-6` for categories.** Graph categories, lanes, and series take these first. They are the Drafting palette in `local` and `artifact` and the host's `--chart-1` to `--chart-6` in `inline`. If a page needs more colors, define them as custom properties for both `:root` (Vellum) and `:root[data-mode="dark"]` (Lightbox). An `inline` page has no `data-mode`, so it always uses the `:root` value. Mix extra colors from the tokens with `color-mix()` where you can, so they follow the host theme.
- **Keep the mode toggle and the template's CSS intact.** Add page CSS in your own `<style>` block. In `local` and `artifact`, the template's body is the vellum sheet, a reading column of `--measure` with padding around it. A wide layout, such as a dashboard or a full-screen graph, overrides `body { max-width }` in its own CSS, and the sheet widens with it. In `inline`, the host sets the width, and the template forces a transparent background and zero margin and padding on `html` and `body`.
- **Leave `html` and `body` to the template.** Don't give them a background, a border, `vh` units, or `height: 100%`. Put backgrounds on inner elements, with tokens. In `inline`, the host draws the frame, so don't wrap the page in an outer card or a banner title.
- **Use the template's components before writing your own.** They are opt-in classes. `.title-block` is a page header holding a `.kicker`, the `h1`, a `.dek`, and a `.meta` row of `<span data-label="Date">…</span>` items. `.stats` is a row of `.stat` tiles, each with a `.stat-value` and a `.stat-label`. `.badge` with `ok`, `warn`, or `danger` marks a status. `.callout` is an aside that needs attention. Wrap a diagram and its `<figcaption>` in a `<figure>`. Figures, quotes, title blocks, and stat rows get construction lines, so leave their margins and padding alone: the spacing keeps each box's lines clear of its content and its neighbors.
- **Diagrams are inline SVG or HTML and CSS.** Draw boxes as `<rect>` or bordered `<div>`s, arrows as `<line>` or `<path>` with a `<marker>` arrowhead, and color them with tokens via `fill="var(--…)"` or `stroke="var(--…)"`. Give each SVG a `viewBox` and `width: 100%` so it scales.
- **Responsive.** The viewport is unknown. Use relative units, wrap wide tables and code in an `overflow-x: auto` container, and stack side-by-side panels below about 640px.
- **Static by default.** Add a script only for interaction the page needs, such as hover highlighting or pan and zoom. The page must still read correctly before any script runs.
- **Check it renders.** Before delivering, view the built page in both modes at desktop and phone width. Run [`scripts/screenshot.sh`](scripts/screenshot.sh) once per view and read the PNGs:

  ```bash
  screenshot.sh page.html desktop-dark.png
  screenshot.sh page.html phone-light.png --width 390 --mode light
  ```

  The script reads the target from the page's first line. It wraps an `artifact` fragment in a minimal document. For an `inline` page, it adds a stand-in host theme for `--mode` and paints a blue host background around the page. If any vellum or desk background shows on an `inline` shot, the page sets its own background: remove it. The script needs Chrome or Chromium. A `local` or `artifact` page opened with `?mode=light` or `?mode=dark` starts in that mode.
