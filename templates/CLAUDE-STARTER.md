# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

{1 paragraph: what this project does, what problem it solves}

## Audience

{Who uses this product/tool. Technical level. What they need to understand in 3 seconds.}

Example:

> AI推進部の中間管理職（non-technical）。画面は3秒で理解できること。技術詳細はcollapsible内。

## Commands

```bash
# Development
npm run dev            # dev server
npm run build          # production build
npm run lint           # linter
npm run test           # test suite

# Architecture guards (run before merge)
npm run guard:{name}   # {what it checks}
```

## Architecture

### Routing

{Router type, basename, route registry location, key route groups}

### State Management

{Global state approach (Context / Zustand / etc), mock data location}

### CSS Architecture

{Token location, layer structure if applicable}

### Key Directories

```
src/
├── components/
│   ├── ui/           # Primitives (shadcn/ui)
│   ├── shared/       # Domain components used on 2+ pages
│   └── layout/       # Shell, sidebar, nav
├── pages/            # Route-level components
├── data/             # Types + mock data
├── lib/              # Utilities
└── styles/           # CSS tokens + layers
```

---

## Design System

新規プロジェクトは [`design/CHARTER.md`](../../design/CHARTER.md) の設計原則に従い、実務 default は root [`DESIGN.md`](../../DESIGN.md) の成果物別 routing に従う。

- **DLS は stratum 一本** (`active/stratum/CLAUDE.md` が採用ガイド)。Clarity / Lucent は凍結 legacy — 新規採用不可
- 中立原則 3 点 (全成果物適用): `design/jp-typography.md` (文字) / `design/writing.md` (言葉) / `design/color.md` (色)

### Domain Color Lock

Domain concept colors are **LOCKED** — do not rename, reshuffle, or repurpose.

| Concept     | Color   | CSS Variable | Usage        |
| ----------- | ------- | ------------ | ------------ |
| {concept_a} | {color} | `--{var}`    | {where used} |
| {concept_b} | {color} | `--{var}`    | {where used} |

Source of truth: `src/{path}/domain-colors.ts`

### Primitive Variant Conventions

Enforce typed variants on shadcn/ui primitives. **No raw className color stacks.**

- `<Button>`: `variant="{list}"` + `size="{list}"`
- `<Card>`: `variant="{list}"` + `size="{list}"`
- `<Alert>`: `variant="{list}"` — never add className color overrides
- `<StatusPill>` (or similar): semantic `tone` prop

**1-off tint rule**: If a tinted card/tile pattern appears on only 1 page, declare a local
`const tintClasses = { emerald: '...', amber: '...' } as const` at the file top.
Do NOT create a shared `InfoTile` or `TintedCard` component for this.

### External Design Integration

When integrating output from external design tools (v0, Figma, HTML explorations):

- **Source of truth**: `{file or tool}`
- **Authoritative aspects**: {layout | colors | spacing | typography | all}
- **Required adaptations**: {import paths, framework-specific fixes, footer/header additions}
- **Prohibited**: {old components, non-sanctioned decorations, framework-specific APIs}

### Optional Source-to-System (S2S) Method Protocol

For source-to-UI work, use S2S only as a lightweight protocol, not a copied framework: start from a source image or written concept brief, then articulate source classification, page narrative, data shape, and substantive content before JSX. If deriving tokens, sync in this order: `tokens.manifest.json` → `tokens.css` → `globals.css @theme inline` → `DESIGN.md`. Verify contrast and raw-color drift with project-local commands, then run the Charter ship check. See `active/source-to-system/CLAUDE.md` for the full Written Concept Brief template; do not create a reusable template/schema/toolkit until a second project proves the repeated need.

---

## Quality Guards

### Automated Checks

Architecture rules that can be verified mechanically **must** be CLI commands, not just
CLAUDE.md prose. Claude occasionally forgets prose rules; CI does not.

```bash
# Examples — adapt to your project:
npm run guard:no-raw-hex       # grep -rn "bg-\[#" src/
npm run guard:no-banned-import # grep -rn "from.*legacy" src/
npm run guard:grid-breakpoints # grep -rEn "(sm|md):grid-cols-[3-9]" src/pages
npm run guard:no-raw-enum      # grep -rn "'supervised'\|'tier1'" src/pages
```

### Pre-Completion Checklist

Before declaring any task complete, run these gates in order:

1. `npm run lint` — no new errors
2. `npm run build` — production build succeeds
3. `npm run guard:*` — all architecture guards pass
4. Visual check at target viewport(s): {desktop width}px + {mobile width}×{height}

---

## Conventions

### Sharing Threshold (2-Page Rule)

- Pattern appears on **1 page** → keep inline
- Pattern appears on **2+ pages** → extract to `components/shared/`
- Don't build configurability for hypothetical future callers
- 3 similar lines beat a premature abstraction

**Anti-pattern examples** (things that should NOT become shared components):

- A 60-char className string that only 1 page uses
- A selector UI pattern used in 1 form
- A gauge/chart used on 1 dashboard

### Label Dictionaries (Enum → Display Text)

**Never render raw enum values** (`'pending'`, `'error'`, `'tier2'`) to the UI.
Define dictionaries in `src/data/types.ts` (or equivalent):

```typescript
export const statusLabels: Record<Status, string> = {
  pending: "Pending Review",
  approved: "Approved",
  rejected: "Rejected",
};
```

Route all UI text through these maps. Status tones map to pill/badge color via a
local file-scoped `const statusTone: Record<Status, ToneName>` record.

### JP Typography & Layout (if applicable)

UI が日本語主体の場合、[`design/jp-typography.md`](../../design/jp-typography.md) (正本、9 ルール + CSS 基盤) に従う — 本 file に複製しない。

---

## Workflow

~/code 配下の project では root governance (`~/code/CLAUDE.md` Non-Negotiables + `instructions/workflow.md` — Plan default / Doom Loop / Generator-Evaluator / Verification) が常に効く — 本 file に複製しない。workspace 外へ export する project のみ、該当規則を自己完結で書き写すこと。

---

## Deployment

{Platform (GitHub Pages / VPS / Vercel / etc)}
{CI workflow location + trigger}
{Known gotchas (lockfile drift, env-specific deps, etc)}

---

## Key Documents

- `{path}` — {what it is, who it's for}
- `{path}` — {what it is}
