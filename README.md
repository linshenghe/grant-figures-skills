# grant-figures-skills

`grant-figures-skills` is a Codex skill set for Chinese grant application figures. It follows the static/dynamic structure used by the local `nature-*` skill family: a short router `SKILL.md`, a `manifest.yaml` for loading rules, shared cross-skill guidance, task-specific static fragments, on-demand references, and deterministic scripts.

第一版只启用内容框架图：

- `grant-figures-content-framework`

技术路线图先预留，不启用：

- `grant-figures-technical-route`

## What This Skill Set Does

The active skill helps Codex create Chinese grant proposal content-framework figures such as:

- 中文基金申请书内容框架图;
- 教育部人文社科、国社科、社科类项目图1;
- 研究问题与主要内容图;
- 像基金本子里的黑白框架图;
- editable draw.io figures with PNG/SVG exports.

The skill deliberately avoids drawing technical-route diagrams in v1. It should not foreground data collection, model steps, yearly stages, questionnaires, interviews, experiments, SEM, grounded theory, or other method-process terms unless a future technical-route skill is explicitly enabled.

## Repository Structure

```text
grant-figures-skills/
├── README.md
└── skills/
    ├── _shared/
    │   ├── core/
    │   │   ├── chinese-grant-context.md
    │   │   ├── drawio-contract.md
    │   │   ├── style-stance.md
    │   │   └── review-loop.md
    │   ├── templates/
    │   │   └── content-framework-base.drawio
    │   └── learning/
    │       ├── raw/
    │       │   └── .gitkeep
    │       └── derived/
    │           ├── .gitkeep
    │           └── style-memory.example.md
    ├── grant-figures-content-framework/
    │   ├── SKILL.md
    │   ├── manifest.yaml
    │   ├── agents/
    │   │   └── openai.yaml
    │   ├── static/
    │   │   ├── core/
    │   │   │   ├── workflow.md
    │   │   │   └── output-contract.md
    │   │   └── fragments/
    │   │       ├── education-humanities.md
    │   │       ├── national-social-science.md
    │   │       └── generic-chinese-grant.md
    │   ├── references/
    │   │   ├── content-framework-patterns.md
    │   │   ├── terminology.md
    │   │   ├── reviewer-criteria.md
    │   │   └── drawio-layouts.md
    │   └── scripts/
    │       ├── export_drawio.sh
    │       ├── learn_drawio_samples.py
    │       └── validate_drawio.py
    └── grant-figures-technical-route/
        └── README-placeholder.md
```

## Active Skill

### `grant-figures-content-framework`

Use this skill when the user asks for:

- 内容框架图;
- 研究内容图;
- 图1;
- 研究问题与主要内容;
- 中文基金本子里的黑白框架图;
- draw.io editable framework figures for Chinese grants.

The required figure logic is:

1. 研究总问题.
2. 核心分析框架.
3. 场景与边界条件.
4. 研究内容模块.
5. Each module's 核心问题、分析维度、主要内容、预期贡献.
6. 最终研究产出.

## Loading Model

`SKILL.md` is only a router. It tells Codex to:

1. Read `manifest.yaml`.
2. Load all shared/core and static/core files listed in `always_load`.
3. Detect `grant_type`.
4. Load exactly one fragment:
   - `education-humanities`;
   - `national-social-science`;
   - `generic`.
5. Load references only when needed.

This keeps routine invocations small while preserving deeper guidance for hard cases.

## Drawing Loop

Each round follows a fixed role loop:

1. Main agent reads the proposal and finds the figure position.
2. Drawing agent creates `.drawio`, `.png`, and `.svg`.
3. Review agent reviews as a Chinese grant reviewer.
4. Main agent decides which comments to adopt.
5. Drawing agent saves a new version. Old versions are not overwritten.

Recommended filenames:

```text
fig1-content-framework.drawio
fig1-content-framework-reviewed.drawio
fig1-content-framework-baseline.drawio
fig1-content-framework-baseline-v2.drawio
```

Exports should use the same stem:

```text
fig1-content-framework-reviewed.svg
fig1-content-framework-reviewed.png
```

## Draw.io Requirements

Every completed figure must produce:

- editable `.drawio`;
- exported `.svg`;
- exported `.png`.

Each box, label, and arrow must remain editable in draw.io. Avoid flattening the figure into a bitmap.

Default export commands:

```bash
/Applications/draw.io.app/Contents/MacOS/draw.io -x -f svg -o output.svg input.drawio
/Applications/draw.io.app/Contents/MacOS/draw.io -x -f png -s 2 -o output.png input.drawio
```

The included helper wraps these commands:

```bash
skills/grant-figures-content-framework/scripts/export_drawio.sh path/to/input.drawio path/to/output-dir
```

By default, it refuses to overwrite existing exports. Use `--force` only for deliberate regeneration.

## Validation

Run Codex skill validation:

```bash
python3 /Users/linsheng/.codex/skills/.system/skill-creator/scripts/quick_validate.py \
  /Users/linsheng/.codex/skill-sources/grant-figures-skills/skills/grant-figures-content-framework
```

Validate draw.io source and exports:

```bash
skills/grant-figures-content-framework/scripts/validate_drawio.py \
  path/to/figure.drawio \
  --svg path/to/figure.svg \
  --png path/to/figure.png
```

Manual visual QA is still required. Open the PNG/SVG and check for overlapping text, empty boxes, isolated modules, and technical-route drift.

Run local script tests:

```bash
python3 -m unittest discover -s tests -v
```

## Local Learning From Approved Figures

The skill set has a local learning area for figures you think look good:

```text
skills/_shared/learning/raw/
```

Put raw editable `.drawio` files there. The raw directory is ignored by Git so private proposal figures do not get published accidentally.

Then run:

```bash
skills/grant-figures-content-framework/scripts/learn_drawio_samples.py
```

This creates:

```text
skills/_shared/learning/derived/style-memory.md
```

Generated files under `skills/_shared/learning/derived/` are also ignored by Git because they can contain labels extracted from private examples. When `style-memory.md` exists, `grant-figures-content-framework` reads it after the default style stance and uses it as local taste memory.

You can also learn directly from specific files without copying them first:

```bash
skills/grant-figures-content-framework/scripts/learn_drawio_samples.py \
  /path/to/good-content-framework.drawio \
  /path/to/good-technical-route.drawio
```

Technical-route examples can teach the visual grammar: side axes, dashed zones, strict grid, typography, and output bands. They do not enable the v1 content-framework skill to draw technical-route figures.

## Installation

Enable only the content-framework skill:

```bash
ln -s /Users/linsheng/.codex/skill-sources/grant-figures-skills/skills/grant-figures-content-framework \
  /Users/linsheng/.codex/skills/grant-figures-content-framework
```

Do not enable `grant-figures-technical-route` until it has its own `SKILL.md`, references, scripts, and validation.

## Development Notes

- Keep `SKILL.md` short and router-like.
- Put always-needed rules in `_shared/core/` or `static/core/`.
- Put grant-type-specific guidance in `static/fragments/`.
- Put deeper judgment material in `references/`.
- Put deterministic export and validation behavior in `scripts/`.
- Keep raw learning samples and generated local style memory untracked unless the user explicitly sanitizes and chooses to publish them.
- Do not add unrelated figure types to v1.

## Public Repo Status

This directory is initialized as a local Git repository and is ready to publish as a public remote repository. Creating the remote public repository requires an explicit external-service action, so do that only after confirming the GitHub owner/name and publish approval.
