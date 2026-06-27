# Draw.io Contract

Every grant figure job must produce editable draw.io source and reviewable exports.

## Required Artifacts

- `.drawio`: primary editable source.
- `.svg`: vector export for Word/PDF workflows and visual review.
- `.png`: high-resolution bitmap export for quick insertion and screenshot review.

## Editability

- Use draw.io shapes, connectors, and text labels; do not flatten the figure into one image.
- Keep text in shape `value` fields or connector labels.
- Keep arrows as connectors, not drawn lines inside a bitmap.
- Use grouped structure sparingly; future editing should remain obvious.

## Export Commands

```bash
/Applications/draw.io.app/Contents/MacOS/draw.io -x -f svg -o output.svg input.drawio
/Applications/draw.io.app/Contents/MacOS/draw.io -x -f png -s 2 -o output.png input.drawio
```

Prefer `scripts/export_drawio.sh` because it checks inputs, creates outputs consistently, and refuses accidental overwrite unless `--force` is passed.

## Validation

Run `scripts/validate_drawio.py` against the source and exports. Then visually inspect PNG for:

- overlapping text or arrows;
- empty boxes;
- isolated modules;
- flowchart-like method pipeline;
- unreadable small labels.
