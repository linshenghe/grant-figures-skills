# Draw.io Layouts

Use this reference when creating or editing draw.io XML.

## Layout Defaults

- Canvas: 1300 x 820 px.
- Margins: 40 px.
- Gutter between major blocks: 18-28 px.
- Module columns: equal widths.
- Use container-like rectangles only when they clarify grouping.
- Keep arrows orthogonal or straight; avoid tangled diagonals.

## Shape Styles

Recommended title:

```text
text;html=1;strokeColor=none;fillColor=none;fontSize=22;fontStyle=1
```

Recommended major box:

```text
rounded=0;whiteSpace=wrap;html=1;fillColor=#F2F3F5;strokeColor=#333333;fontSize=16;fontStyle=1
```

Recommended module box:

```text
rounded=0;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#555555;fontSize=13;spacing=8
```

Recommended output box:

```text
rounded=0;whiteSpace=wrap;html=1;fillColor=#E8ECEF;strokeColor=#333333;fontSize=15;fontStyle=1
```

Recommended arrow:

```text
endArrow=block;html=1;rounded=0;strokeWidth=1.2;strokeColor=#333333
```

## XML Notes

- Use an uncompressed `.drawio` file when generating programmatically. It is easier to inspect and patch.
- Each visual element should be an `mxCell` with `vertex="1"` or `edge="1"`.
- Text belongs in `value` attributes.
- Use `&lt;br&gt;` inside values for line breaks.
- Give meaningful `id` values such as `module-1`, `output-layer`, `edge-framework-module-1`.

## Visual QA

After export, inspect PNG at full size and at Word-like size. If text overlaps or looks cramped, reduce text, not font size below 12 px.
