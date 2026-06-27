# Review Loop

Each drawing round has fixed roles.

## Required Loop

1. Main agent reads the proposal, finds the figure position, and extracts surrounding context.
2. Drawing agent creates `.drawio`, `.png`, and `.svg`.
3. Review agent reviews as a Chinese grant reviewer.
4. Main agent decides which suggestions to adopt.
5. Drawing agent saves a revised version with a new filename, never overwriting the prior version.

When actual subagents are unavailable or unauthorized, run the same roles sequentially in the current thread and label the passes.

## Version Names

Use names such as:

- `fig1-content-framework.drawio`
- `fig1-content-framework-reviewed.drawio`
- `fig1-content-framework-baseline.drawio`
- `fig1-content-framework-baseline-v2.drawio`

Exports should share the same stem:

- `fig1-content-framework-reviewed.svg`
- `fig1-content-framework-reviewed.png`

## Main Agent Decision

Do not blindly apply every review comment. Accept comments that improve grant fit, content-framework identity, module correspondence, terminology, layout clarity, or output explanation. Reject comments that turn the figure into a method workflow, add ungrounded claims, or overcomplicate the diagram.
