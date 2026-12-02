---
name: design-md
description: Build or restyle UI to match a known brand's design system using a ready-made DESIGN.md. Use when the user names a brand or site to imitate, or asks for a design reference.
argument-hint: "<brand>"
disable-model-invocation: true
---

# design-md

`${CLAUDE_PLUGIN_ROOT}/vendor/design-md/` has one folder per brand. Each holds a `DESIGN.md` (the brand's design tokens, components and rules, written for coding agents) and a short `README.md`.

1. List the brands with `ls "${CLAUDE_PLUGIN_ROOT}/vendor/design-md"`. The brand is the argument; if none was given, ask. If the brand is not in the list, say so and offer the closest one. Do not invent a design system.
2. Read that brand's `DESIGN.md` in full before writing any UI.
3. Build to it: colours, type, spacing, component patterns. If the project already has its own design system, ask which one wins.
4. To keep a design in a project, copy the file to the project root as `DESIGN.md`.

These files are a third party's analysis of real brands. Use them as a style reference. Do not copy logos or trademarks.
