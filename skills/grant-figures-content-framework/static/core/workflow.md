# Workflow

Follow this workflow every time.

## 1. Intake

Read the application text, notes, figure placeholder, section headings, and nearby paragraphs. Extract:

- funding type and discipline;
- proposed title or theme;
- one-sentence research problem;
- key concepts and boundary conditions;
- research contents already listed in the text;
- expected outputs or contributions.

If the proposal text is missing, ask for it or create only a clearly marked skeleton template.

## 2. Figure Contract

Before drawing, write a compact figure contract in notes or the response:

- 图位: e.g. 图1 内容框架图.
- grant_type: detected axis value.
- central problem: one sentence.
- module count: normally 3-5.
- output stem: e.g. `fig1-content-framework`.
- local style memory: present or absent.

If local style memory exists at `../_shared/learning/derived/style-memory.md`, read it now. Apply its visual grammar only after grounding the content in the current proposal.

## 3. Structure

Choose a content-framework pattern. Use `references/content-framework-patterns.md` if the structure is not obvious.

Recommended first draft:

- top box: 研究总问题;
- second row: 核心分析框架 plus 场景与边界条件;
- middle row: 3-5 research content modules;
- within each module: 核心问题 / 分析维度 / 主要内容 / 预期贡献;
- bottom row: 最终研究产出.

For dense applications, consider the side-axis matrix pattern if it matches the source text and local taste memory.

## 4. Draw

Use `_shared/templates/content-framework-base.drawio` when it is close enough. Otherwise create a new draw.io XML file following `references/drawio-layouts.md`.

Keep the source editable. Use connector arrows for logical relations. Avoid small text and dense paragraphs.

## 5. Export And Validate

Run:

```bash
scripts/export_drawio.sh path/to/figure.drawio path/to/output-dir
scripts/validate_drawio.py path/to/figure.drawio --svg path/to/figure.svg --png path/to/figure.png
```

If export is unavailable, still save and validate `.drawio`, then report that PNG/SVG export was not verified and include the exact command to run.

## 6. Review And Revise

Run the review loop from `_shared/core/review-loop.md`. The review pass must produce 5-8 actionable comments and a revised structure proposal. Save the revised figure as a new version.
