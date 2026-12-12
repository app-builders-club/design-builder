---
description: Generate a design spec (markdown) for a web page. Spec lands in design/pages/<name>.md. No code emitted — use /build for that.
argument-hint: "[what to design — e.g. 'landing', 'pricing', 'about']"
---

Read [host compatibility](../references/host-compatibility.md) before executing this workflow.

# /design-builder:design_page — generate a web page spec

You produce a **design specification** (markdown) for a web page. The spec lands in `design/pages/<name>.md`. You do NOT emit code — that's `/design-builder:build`'s job. Activate the `design` skill (`skills/design/SKILL.md`).

Read [product context](../skills/design/references/product-context.md) and follow the existing-product or quick-start route.

The user's argument names the page — e.g. `landing`, `pricing`, `about`, `signup`. Map natural language to a `page_type` value from the 11 valid `inspiration_pages` page_types (`marketing_landing`, `pricing`, `signup`, `about`, `blog_index`, `blog_post`, `portfolio`, `ecommerce_home`, `product_listing`, `product_page`, `careers`).

## Phase 1 — Project context and system check

Read these three files from `design/`:
- `design/design-system.md`
- `design/style-guide.md`
- `design/content-library.md`

Read available files fully and inspect actual project tokens, components and adjacent pages. Missing foundation files do not require setup: use the brief and project context, recording provisional decisions/gaps in the spec. Offer full `/design-builder:setup` only when a full foundation is wanted. Capture for use later in this run:
- Stack (from `design-system.md ## Stack`).
- Palette role mappings, typography, motion dial, anti-pattern bans (from `design-system.md`).
- Contrast rules, touch targets, platform constraints (from `style-guide.md`).
- Voice & tone principles, state patterns (from `content-library.md`).

Also read `design/.cache/interview.json` when present for dial values (DENSITY, MOTION_INTENSITY, VARIANCE). Otherwise infer conservative values from the project/brief and label assumptions.

## Phase 2 — Documentation check

Reuse documentation already supplied. If the brief is sufficient, skip both this question and Phase 2b. Ask only for missing material input:

> "Got documentation / PRD / brief for this page? (paste / file path / Figma URL / Notion URL / nothing)"

Branch on the response:

- **File path:** `Read` the path. Capture the full content as the page's source-of-truth for purpose, features, content.
- **Pasted text:** Capture verbatim from chat.
- **Figma URL:** Call `mcp__plugin_design-builder_figma__get_design_context` and `get_screenshot`. Capture metadata + screenshot.
- **Notion / external URL:** if the URL is not Figma, ask user to paste the relevant content (we don't have generic web-fetch in this command's allowed tools).
- **Nothing:** proceed to Phase 2b (content interview).

If documentation was supplied: **do NOT paraphrase it back to the user**. Use it as input. Skip Phase 2b entirely.

## Phase 2b — Scoped brief (only missing essentials)

Resolve platform, audience/main task, mandatory content and hard constraints. Reuse known answers; ask a short bundled question only when needed. Derive common edge cases and conservative motion defaults rather than requiring a full interview. Select a brief-supported direction (or offer meaningful alternatives when the user has not delegated it). Preserve supplied animation preferences and constraints.

Capture available purpose, key_elements, edge_cases and animation_intensity_override in `design/.cache/page-<slug>-interview.json` if useful; absent cache is not a blocker.

## Phase 3 — Reference resolution

Use the shared Layer 1 resolver and Layer 2 filters from `skills/design/SKILL.md`:

### 3.1 Map argument → page_type

| User says | page_type |
|---|---|
| "landing", "marketing", "homepage" | `marketing_landing` |
| "pricing", "plans" | `pricing` |
| "signup", "register", "join" | `signup` |
| "about" | `about` |
| "blog list", "blog index", "articles" | `blog_index` |
| "blog post", "article" | `blog_post` |
| "portfolio", "work" | `portfolio` |
| "store", "shop home" | `ecommerce_home` |
| "product list", "catalog" | `product_listing` |
| "product detail", "product page" | `product_page` |
| "careers", "jobs" | `careers` |

Off-list web requests (`dashboard`, `settings`, `wizard step`) stay in `design/pages/` and the existing web stack. Do not redirect them to native. Inspect neighbouring screens and states, seek a relevant section purpose where available, then use project-context/local fallback if no exact reference exists; disclose the catalogue gap.

### 3.2 Vocabulary check

When MCP is available, before a catalogue query call `mcp__designlib__list_inspiration_page_facets` once. Map the system's mood/direction language (from `design-system.md ## Direction`) to actual MCP facet values BEFORE building filters. Never invent facet values like `cinematic` or `nocturnal` — translate first.

### 3.3 Structural axis check

Read VARIANCE from `.cache/interview.json`. If `VARIANCE >= 7` OR `design-system.md ## Layout posture` exists, the selection MUST consider a structural axis (`signature` like `off_grid`, `asymmetric`, `scroll_narrative`, OR `good_for_stage` matched to the page's anchor section). Mood-only filtering at high VARIANCE is the documented v2.0 failure mode.

### 3.4 Build filters and fetch

Call `get_design_reference(type='page', filters={platform:'web', page_type, hard_constraints:{appearance}, preferences:{mood, industry, style_family}}, limit=3)` with only known, applicable values. Put a field in hard_constraints only when required by the project/brief; never put it in both objects. Omit unsupported page_type for off-list requests and use a relevant good_for_stage instead. The resolver capability-detects recommend_references and preserves exact-list/local fallback. Preferences rank rather than form a rigid AND; purpose and hard requirements never relax. Consider composition and interaction diversity, not id order or palette alone. Treat partial_matches only as labelled analogues; an incomplete pool is not proof the full catalogue has no match.

### 3.5 Present cards

For each result, render this reference card:
```
▸ <title>  (id: <id>, source: <designlib_mcp | landing_pattern_fallback>)
  Description: <description>
  Use when: <use_when>
  Why it works: <why_it_works if available; otherwise "deep-fetch will load this">
  Media: <observed preview if loaded; otherwise unverified/server-local/missing, text-only>
  Match: <match or partial analogue; mismatches and incomplete-pool caveat>
```

Use the media contract in `inspiration_pages.md`: url_guess is unconfirmed, relative screenshot_path is server-local, and an absolute HTTP(S) preview is only a candidate until observed loading. Text-only cards are valid. Ask for a direction choice if consequential and unresolved; when delegated, choose with a reason and continue.

### 3.6 Deep-fetch the picked reference

For an inspiration page, call `get_inspiration_page(page_id=picked.id)` to read its palette, typography, section structure, primary CTA and generation guidance. For a catalog landing pattern, call `get_landing_pattern(pattern_id=picked.id)`. Keep the original source label for local, project and partial analogues.

### 3.7 Per-section anchor resolution

For each planned section, identify the project evidence or reference that anchors its composition. For a section that needs more evidence:
1. Map to a `good_for_stage` present in live facets, such as `hero_section`, `cta_band`, `feature_blocks`, `form_design`, `data_display` or `footer_only`. If a suitable facet is absent, reuse adjacent project patterns, local guidance or the page-level reference.
2. Call `get_design_reference(type='page', filters={platform:'web', good_for_stage:<stage>, hard_constraints:{appearance:<required theme>}, preferences:{mood:<system primary mood>}}, limit=3)` using applicable values. Keep purpose and hard constraints; rank preferences.
3. Choose a structurally useful match and capture the composition. Fetch detail using the tool for the chosen source. Partial analogues keep their mismatches visible.
4. Record the source or gap in the spec.

### 3.8 Animation lookup (gated)

Run animation lookup only if all of:
1. Stack is React (`package.json` deps include `react`).
2. At least one motion signal: `MOTION_INTENSITY >= 6` (from the system or brief) OR (`appearance=dark` AND `page_type ∈ {marketing_landing, portfolio, signup}`).

For each candidate animation surface (max 2 per page):
- Build filters (`category`, `complexity`, `style_tag`, `use_when`).
- Call `get_design_reference(type='animation', filters={...}, limit=3)`.
- Drop-and-retry on empty: drop `style_tag`, then `use_when`. Don't relax `category` or `complexity`.
- Deep-fetch top result; capture `component_filename`, `libraries`, `placement`, `interactivity`, and the first ` ```tsx ` block from `prompt_text`.
- The animation choice is **fixed in the spec** (this command writes the chosen `animation.id`, `component_filename`, and `libraries` into `## Animations`). `/build` will vendor the actual file later — don't vendor here.

## Phase 4 — Spec generation

Draft the spec in the format defined by [`skills/design/references/page-spec-format.md`](../skills/design/references/page-spec-format.md). Use:

- Title block: page name (Title Case from argument), today's date, picked inspiration_page IDs.
- Purpose: from product context, supplied documentation or the scoped brief.
- Reference anchor: primary id + per-section anchors from 3.7 + lifted prose triad.
- Layout posture: from `design-system.md ## Layout posture` (if present), applied to this page's section sequence. Required when VARIANCE ≥ 7 — must include at least one of: off-grid asymmetric block, scroll-narrative pinned section, or section-order break.
- Sections: fill all six fields in the template. Reference existing tokens when present, or record proposed mappings for this surface.
- Edge cases: adapt relevant project state patterns or specify states in the brief.
- Components needed: reflect the actual or selected stack and reusable components.
- Animations: from 3.8 results, listing `<descriptive name> — <animation.id>, library: <list>, surface: <section name>`.
- Risks taken & gaps: include only if 3.7 had no anchor for some section, OR the page hit a Distinctiveness Gate concern that couldn't be fully addressed in the spec.

If the slug already exists at `design/pages/<slug>.md`: ask before overwriting:
> "`design/pages/<slug>.md` already exists. (1) Overwrite (2) Save as `<slug>-v2.md` (3) Cancel?"

## Phase 5 — Final gate

Run all six Layer 2 filters: Direction, Dials, Aesthetics, Anti-Patterns, Distinctiveness Gate (HARD-with-1-retry), Output Rules. Record unresolved gaps in the draft, then write `design/pages/<slug>.md`.

After spec written, present 4 options:

> "✓ Spec ready: `design/pages/<slug>.md`.
>
> **What's next?**
> 1. **Move to Figma** (build frames + text in your Figma project — needs Figma MCP)
> 2. **Already in Figma manually** (skip)
> 3. **Straight to code** — `/design-builder:build <slug>`
> 4. **Another page** — `/design-builder:design_page <name>` (useful if you want to plan multiple pages before building)"

On (1): check whether `mcp__plugin_design-builder_figma__authenticate` is available. If yes, invoke the `design-builder:figma-use` skill via the Skill tool (it handles the actual Figma orchestration). If no Figma MCP wired up: surface the figma-use README path so the user can connect it first.

On (2)/(3)/(4): emit the corresponding `Next:` block and stop. For example, `Next: /design-builder:build <slug>` for implementation, or `/design-builder:design_page <name>` for another spec.

## Failure modes to avoid

- **Skipping project context.** Read available system files and actual tokens; missing foundation files do not block a scoped spec or require a full interview.
- **Paraphrasing supplied documentation.** When the user gives docs in Phase 2, USE the docs — don't restate them. Phase 2b only fires when no docs.
- **Mood-only filtering at VARIANCE ≥ 7.** Phase 3.3 mandates a structural axis. Skipping reproduces the v2.0 "system looks bold but page looks linear" failure.
- **Ignoring section context.** Tie each planned section to its role and project evidence. Resolve additional anchors for composition decisions that remain open.
- **Vendoring the animation in this command.** `/design_page` records the chosen `animation.id` in `## Animations`. `/build` does the actual file vendoring (Phase 3.2).
- **Writing code.** This command writes a markdown spec only. If the user asks for code, point them at `/design-builder:build`.
- **Calling `get_inspiration_page(id=...)`.** The param is `page_id`.
- **Treating MCP filters as arrays.** They're singular. Multi-value = multi-call + dedupe.
