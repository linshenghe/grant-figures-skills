---
name: grant-figures-content-framework
description: Use when creating or revising Chinese grant application content-framework figures, research-content diagrams, 图1, 研究问题与主要内容图, or editable draw.io source for education humanities, national social science, or similar Chinese social-science proposals; especially when the user wants a black-and-white grant-style framework figure instead of a technical route, data collection workflow, model pipeline, or yearly plan.
---

# Grant Figures Content Framework — Router

This skill creates Chinese grant application content-framework figures. The first-class output is editable draw.io source, with PNG and SVG exports as review artifacts.

Do not draw from memory. Load the routed files, then follow the workflow.

## Routing Protocol

1. Read [manifest.yaml](manifest.yaml).
2. Read every file listed under `always_load`.
   - If `../_shared/learning/derived/style-memory.md` exists, read it after the default style stance. Treat it as the user's local taste memory, but do not let it override the content-framework vs technical-route boundary.
3. Detect `grant_type` from the application text, cover sheet, headings, or user note:
   - `education-humanities` for 教育部人文社科, 教育学, 高校思政, 教育治理, 人文社科类教育项目.
   - `national-social-science` for 国家社科基金, 国社科, 哲社, 社科重大/一般/青年项目.
   - `generic` when the type is unclear or broader Chinese humanities/social-science funding.
4. Read only the matching fragment under `static/fragments/`.
5. Use references on demand:
   - `references/content-framework-patterns.md` when choosing the figure structure.
   - `references/terminology.md` when naming modules, dimensions, contributions, or outputs.
   - `references/reviewer-criteria.md` before review or when dispatching a review agent.
   - `references/drawio-layouts.md` when constructing or editing draw.io XML.
   - `../_shared/learning/derived/style-memory.md` when the user asks to follow previously approved figures or local taste.

## Execution Contract

- Locate the figure position and surrounding application text before drawing.
- Build a content-framework figure, not a technical route diagram.
- Save `.drawio` first, then export `.svg` and `.png`.
- Keep every box, label, and arrow editable.
- Never overwrite a prior meaningful version; save revised diagrams with a new suffix.
- Run `scripts/validate_drawio.py` on the draw.io source and exported files.
- Use `scripts/export_drawio.sh` for exports when draw.io CLI is available.

If real subagents are available and authorized, use separate drawing and review agents. Otherwise perform the drawing pass and reviewer pass sequentially in the current thread, clearly separating roles and preserving versioned files.
