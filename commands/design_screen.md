---
description: Generate a design spec (markdown) for an app screen (iOS / native). Spec lands in design/screens/<name>.md. No code emitted — use /build for that.
argument-hint: "[what to design — e.g. 'onboarding', 'home', 'profile', 'paywall']"
---

Read [host compatibility](../references/host-compatibility.md) before executing this workflow.

# /design-builder:design_screen — generate an app screen spec

Identical structure to `/design-builder:design_page` with iOS / native specifics. Spec lands in `design/screens/<name>.md`. Activate the `design` skill.

The user's argument names the screen — e.g. `onboarding`, `home`, `profile`, `paywall`, `feed`, `detail`, `settings`. Map to a screen-type vocab:

| User says | screen_type |
|---|---|
| "onboarding", "first run" | `onboarding` |
| "home", "main", "feed entry" | `home_screen` |
| "feed", "list", "timeline" | `feed` |
| "detail", "view", "show" | `detail_view` |
| "settings", "preferences" | `settings` |
| "paywall", "upgrade" | `paywall` |
| "profile", "account" | `profile` |
| "tab root", "tab bar" | `tab_bar_root` |
| "modal", "sheet" | `modal_sheet` |

Off-list → ask user to pick the closest or generate freely.

## Phase 1 — Project context and system check

Follow [product context](../skills/design/references/product-context.md) and `/design_page` Phase 1: read available system files, actual native tokens/components and adjacent screens. Missing foundation files do not block a scoped brief/spec; label provisional decisions. Full setup remains optional.

Confirm stack is iOS-compatible (`stack.target == "ios"` or `cross`). If stack is web-only: redirect to `/design_page` and stop.

## Phase 2 — Documentation check

Same as `/design_page` Phase 2 — reuse supplied documentation; ask only for missing material input.

## Phase 2b — Scoped native brief

Use `/design_page` Phase 2b: resolve only missing essentials and select a direction. Also resolve how the screen is entered and left (tab, push, modal, sheet/detents); infer standard native navigation from context and label assumptions when safe. Capture `navigation_context` alongside purpose/content/states in `design/.cache/screen-<slug>-interview.json` if useful. No mandatory full interview.

## Phase 3 — Reference resolution

inspiration_pages is **web-only** — do not query it. Use:

### 3.1 Map argument → reference type

For these native screen types, start with the existing product's navigation and component patterns. A relevant landing pattern can inform a specific structure if the tool is available. Use local native guidance and iOS HIG when there is no suitable pattern.

### 3.2 Build filters

Resolve via `get_design_reference(type='landing_pattern', filters={platform:'ios', keyword:<relevant structural term>}, limit=3)` when a remote pattern would help. Check the live schema. Existing DesignLib servers support `keyword` and `cta_placement` for this entity.

### 3.3 Present cards

Same card format as `/design_page` Phase 3.5, but `source` line shows `landing_patterns` (or `ios_hig_fallback` if empty).

### 3.4 Deep-fetch picked reference

For a catalog pick, call `get_landing_pattern(pattern_id=picked.id)`. For a local pick, cite the applicable project or HIG guidance.

### 3.5 Per-section anchor resolution

For sections such as onboarding steps or settings groups, use relevant native components and navigation patterns. Use an additional remote keyword query only when a specific unresolved composition benefits from it.

### 3.6 Animation lookup

Animation catalog is React-only. For SwiftUI / native iOS — DO NOT call the animations MCP. Instead, for each section that warrants motion, derive a HIG-compliant spring/transition spec from `references/ios/motion.md` and write it directly into `## Animations` in the format `<descriptive name> — spring(response: <s>, dampingFraction: <d>), trigger: <event>`.

## Phase 4 — Spec generation

Draft the spec in the format defined by [`skills/design/references/screen-spec-format.md`](../skills/design/references/screen-spec-format.md). Include the page spec sections and the iOS-specific 4a (Navigation context), 4b (Gestures), 4c (Safe areas).

For 4a: from the scoped navigation brief or supplied docs.
For 4b: derive from screen_type — feeds get pull-to-refresh, lists get swipe-to-action, detail views get swipe-back, modals/sheets get swipe-to-dismiss; defaults are always called out as `Standard navigation gestures only` if nothing custom.
For 4c: from `style-guide.md ## Platform constraints` iOS block.

If the slug already exists: ask before overwriting (same as `/design_page`).

## Phase 5 — Final gate

Run all six Layer 2 filters, including Distinctiveness Gate with one retry, and write `design/screens/<slug>.md`. Then follow the same four options as `/design_page` Phase 5. Use iPhone artboard sizes if the user requests Figma frames for an iOS spec.

## Failure modes to avoid

- **Querying inspiration_pages.** Web-only entity. Returns nothing for `app_screen` semantics. Use `landing_patterns` / iOS HIG.
- **Vendoring React animations into iOS specs.** Animation catalog is React-only. iOS gets HIG spring specs in markdown form.
- **Skipping `## Navigation context` / `## Gestures` / `## Safe areas`.** All three are mandatory per `screen-spec-format.md`. `/build` errors if missing.
- (Plus all `/design_page` failure modes that apply equally — Phase 1 system check, doc paraphrasing, etc.)
