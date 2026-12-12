---
description: Improve an existing design — light audit + apply concrete fixes to user code or Figma. Preserves the foundation; optional verification screenshots/cache go under design/.
argument-hint: "[target — file path, directory, Figma URL, or 'screenshots'] [--restructure]"
---

Read [host compatibility](../references/host-compatibility.md) before executing this workflow.

# /design-builder:improve — improve an existing design

You take a piece of existing design and make it concretely better. You DON'T produce a P0-P3 audit report (that's `/review`'s job).

Two modes — pick based on the argument:

- **Default (mechanical mode).** Specific, scope-limited fixes: token swaps, anti-pattern removal, contrast bumps, motion-property fixes, accessibility-fixable subset. Composition is preserved.
- **`--restructure` mode.** Composition rebuild for one or more weak sections — replaces a generic section with one anchored on a fresh inspiration_pages reference filtered by `good_for_stage`. Use when an audit's creative P1 recommendation is "thread X through" / "rebuild Y as Z" / "section feels generic". DO NOT use mechanical mode for these — the documented v2.0 failure is gluing decorative fragments onto a generic section instead of rebuilding it.

Activate the `design` skill (`skills/design/SKILL.md`) and follow [product context](../skills/design/references/product-context.md): inspect the real product/system, preserve its identity, and capture an available browser baseline before changes.

## Phase 1 — Resolve target

Parse the argument:
- File path or directory (e.g. `src/pages/landing.tsx`, `src/components/`) — read with `Read` / `Glob` + `Read`.
- Product route (HTTP(S) URL) — inspect the supplied route in the browser when available and identify the corresponding project files before editing.
- Figma URL (`figma.com/design/...?node-id=...`) — call `mcp__plugin_figma_figma__get_design_context` and `get_screenshot`.
- `screenshots` (literal) — list `design/screenshots/`, treat the latest screenshots as the target.
- `--restructure` flag — if present, jump to the `--restructure` branch in Phase 2 instead of the mechanical-fix branch.
- Combination: argument may include multiple, separated by spaces.

If no argument: ask the user what to improve. Don't scan the whole repo by default — too noisy.

Read `design/design-system.md`, `design/style-guide.md`, and `design/content-library.md` if they exist. Inspect actual project tokens/components and neighbouring screens even when these files are absent. Fixes must reuse the existing system; a11y findings reference rules from `style-guide.md`; voice & tone deviations reference principles from `content-library.md`. Do not invent new tokens unless explicitly requested.

**Mode selection heuristic.** If the user invoked `/improve` after a `/review` that flagged composition / distinctiveness / "section feels generic" / "thread X through" issues — default to suggesting `--restructure` for those specific sections. If user invoked `/improve` on a fresh design (no prior review) — default to mechanical mode. When ambiguous, ask: "Mechanical patches (tokens, anti-patterns, a11y) or restructure (rebuild a section from a fresh reference)?"

## Phase 2 — Light audit (no full report)

### Mechanical mode (default)

Walk the target through these dimensions and capture concrete fixable items only:

1. **Tokens.** Hardcoded hex / font-family / spacing values that should reference tokens.
2. **Anti-patterns** (BAN 1-4 from `SKILL.md`). Any side-stripe borders, gradient text, AI-color (cyan-on-dark, purple-blue gradient), 3-equal-card rows.
3. **Accessibility — fixable subset.** Missing alt on `<img>`, missing `aria-label` on icon-only buttons, missing focus state, contrast under WCAG AA where token swap fixes it (cross-check against design/style-guide.md ## Accessibility floor — the contrast table tells you which token swaps actually pass for THIS palette).
4. **Typography hierarchy.** Heading levels skipped (h1 → h3), inconsistent display/body pairing relative to `design/design-system.md`.
5. **Motion.** `window.addEventListener('scroll')` (replace with IntersectionObserver), animations on properties other than `transform`/`opacity` (web). Walk the P0 / P1 lists in `skills/motion/references/anti-patterns.md` against the target — every P0 hit (missing `prefers-reduced-motion`, infinite UI loops, layout-property animation) is a fixable item; every P1 hit (linear easing, multi-second UI fade, two animation engines in one component) is a candidate fix.
6. **Distinctiveness Gate — mechanical subset only.** Token-swap-fixable items (e.g. swap a generic Inter-only stack for the system's font pair, replace `--ink-muted` with `--ink-muted-strong` on small nav text).
7. **Motion gap (web/React only).** If `design/design-system.md` declares `MOTION_INTENSITY >= 6` AND the target file/section has zero animation imports (no `framer-motion`, `motion`, `gsap`, no `<motion.*>` JSX, no Framer hooks, no `useScroll`/`useSpring`/`useTransform`) — surface as a **residual**, not an auto-fix. Format: *"Motion dial is `<X>` but `<file:line>` has no animation. Run `/design-builder:improve <target> --restructure` and pick a `category=hero|background` animation, OR run `/design-builder:design_page <name>` then `/design-builder:build <name>` to regenerate the page with the dial honored."* Auto-vending an animation into existing user code without rebuild context is the documented v2.0 "gluing decor onto generic sections" anti-pattern — flag the mismatch, do not patch it.

8. **Voice & tone (mechanical subset).** Microcopy that contradicts `design/content-library.md ## Voice & tone` anti-examples (e.g. "Oops!" in error states, exclamation marks in form validation, hedging language in transactional copy). Surface as concrete swaps with the suggested replacement from `content-library.md`.

**Skip pure judgment calls in this mode** (composition rebalancing, focal point reweighting, "thread X through Y", "rebuild Z section"). Those require `--restructure` — surface them with: "These items need composition rebuild. Run `/improve <target> --restructure` for that. Mechanical fixes proceeding now."

### `--restructure` mode

Different shape entirely. You're rebuilding one or more weak sections from a fresh reference, not patching them.

1. **Identify target sections.** Either user named them ("rebuild StatsBand and FinalCTA") or you infer from the prior `/review` report's creative P1 items. List them explicitly; use the already authorized scope, asking only if consequential scope/direction remains unresolved.
2. **Per-section anchor resolution.** For web, map each target section to an available `good_for_stage`; call `get_design_reference(type='page', filters={platform:'web', good_for_stage:<stage>, hard_constraints:{appearance:<required theme>}, preferences:{mood:<system mood>, industry:<brief industry>}}, limit=3)` with applicable values only. Choose by relevance and composition or interaction diversity. Use the detail tool that corresponds to the chosen catalog source. Label partial analogues and keep the project requirements. If a web stage is unavailable, continue with project-context or local guidance and disclose the gap. For native, use neighboring screens and the native reference path in `/design_screen`.

   **Optional media/live capture.** Follow `inspiration_pages.md` media contract. `url_guess` / `media.source_url_guess` is unconfirmed: never automatically open, verify or capture it. A relative `screenshot_path` is server-local and text-only. An absolute HTTP(S) preview candidate is unverified until a browser actually loads it; a failure falls back to text-only. Capture a live anchor only from an explicit confirmed `media.source_url`, or a page separately identified/authorized by the user. Never use the nonexistent `inspiration_page.url` field. If an eligible URL and browser are available, load the `playwright-cli` skill, capture at 1440×900 to `design/.cache/inspiration/<page_id>.png`, cap one capture per anchor, and close the session. If unavailable, state that the plan uses text metadata rather than observed pixels.

3. **Constraint check against `design/design-system.md`.** The fresh anchor must respect the system's palette / typography / token rules. If it conflicts (e.g. anchor uses gradients but system bans them), retain the project constraint and choose a compliant anchor or transfer only the useful composition. Do not silently relax a hard requirement.
4. **Plan the rebuild.** Consider meaningfully different approaches on the same real content when the problem is structural; explain the user task each supports. Choose when design judgment is delegated, otherwise resolve the direction before applying. State for each target section: old composition → new composition (concrete language: "left-aligned 3-column stats" → "off-grid stats with diagonal connecting hairlines, anchor on `page_xyz`"). NEVER plan as decorative addition to the existing composition — that's the documented v2.0 failure where decorative fragments got glued onto generic sections.
5. **Distinctiveness Gate runs HARD on the rebuild plan**, not on the current code. If the new composition fails Q1/Q4/Q7, pick a different anchor before proceeding. Q7 must identify a load-bearing decision tied to the user task, content or product identity. Adding a decorative animation never repairs a failed Q7; revise the composition/interaction or disclose the gap. Reduced-motion use must retain the task and identity.
6. **Optional motion planning.** For a React rebuild with a brief-supported motion need, use `get_design_reference(type='animation')` for the hero, a CTA band at `MOTION_INTENSITY >= 7` or feature blocks at `MOTION_INTENSITY >= 8`. Record up to two selected surfaces across the run after the composition passes the gate. Check required libraries in `package.json` before including an animation in the implementation plan.

## Phase 3 — Plan fixes

### Mechanical mode

Print the fix list to the user:

```
Found <N> fixable items. Plan:

1. <file:line> — <what's wrong> → <what to change>
2. ...
N. ...

Scope: <already authorized fixes; unresolved choices if any>
```

Apply routine reversible fixes already authorized by the request. Ask only for an unresolved consequential choice or scope expansion, with the concrete options ready to review.

### `--restructure` mode

Print the rebuild plan per section:

```
Restructure plan:

§ <section name> (<file:lines>)
  Old: <one-line composition description>
  New: <one-line composition description>
  Anchor: <inspiration_page id> (good_for_stage=<stage>, mood=<m>)
  Why: <one-line — what brief / system constraint this serves>
  Risk: <one-line — what changes for the reader>

§ <next section>
  ...

Direction: <chosen with reason when delegated; otherwise unresolved options>
```

Proceed within the authorized scope once the direction is resolved. If the user rejects an anchor, offer another relevant composition; do not add a routine confirmation gate.

## Phase 4 — Apply

### Mechanical mode

For each authorized fix:
- File-based: use `Edit` with exact `old_string` / `new_string`. Confirm read of the file first if not already read.
- Figma-based: load `skills/figma-use/SKILL.md` and inspect the available write tool. Apply changes when the user requested editing that Figma file and access permits it; otherwise produce a concrete patch description with the access limitation.

After each fix is applied, briefly note "✓ <file:line> — <what changed>".

### `--restructure` mode

For each authorized section:
- Read the target file fully if not already read.
- Replace the section's composition with the new one (use `Edit` for surgical replacements; use `Write` only if the entire file is being rewritten).
- For selected catalog motion with available dependencies, fetch `get_animation(animation_id=...)`, take the first TSX recipe from `prompt_text` and vendor it under the project's animation components path when needed.
- Apply system tokens (no raw hex, no hardcoded font names — same constraints as `/build`).
- Note "✓ <file> § <section> — rebuilt from anchor <id>".
- After all sections done, run the layout-distinctiveness check in `skills/design/references/distinctiveness-gate.md` against the modified page. If the page still reads as default linear posture, the rebuild was insufficient — flag it.

## Phase 5 — Verify

After all fixes applied:
- Re-read affected files. Run all six Layer 2 filters: Direction, Dials, Aesthetics, Anti-Patterns, Distinctiveness Gate (appropriate scoped mode), Output Rules.
- Follow `product-context.md` browser verification: compare before/after at 375px and 1440px, inspect long text/overflow, keyboard and primary action. Report observations or exact unavailable checks, never an assumed visual pass.
- Run the project's relevant build, lint or test commands when available. Report actual results and any unavailable checks; do not substitute visual inspection of source for an executed check.
- Run `node "$DESIGN_BUILDER_ROOT/skills/design/scripts/detect-antipatterns.mjs" --fast <project_root>` if the file scope is web → compare the actual count against baseline and report unchanged/increased counts honestly; do not assume every scoped fix changes this detector.

## Phase 6 — Next-step block

End with a `Next:` block:
- "✓ Applied <N> fixes in <files>. **Next:** `/design-builder:review` — verify the fixes haven't broken composition."
- (Some fixes deferred) "✓ Applied <X> of <Y> fixes; <Y-X> need design judgment (see residuals list above). **Next:** `/design-builder:review <target>` for the full picture, then handle residuals manually."

## Failure modes to avoid

- **Producing a P0-P3 report.** That's `/review`. You produce mechanical fixes.
- **Editing files you didn't read first.** `Edit` will fail; even if it works, you might miss surrounding context.
- **Inventing tokens.** Use `design/design-system.md` tokens; if a fix needs a token that doesn't exist, flag it as a residual ("propose adding `--color-warning` to system, then return to apply").
- **Writing Figma without the prerequisite.** Load `skills/figma-use/SKILL.md` before any authorized Figma write and respect the available file access.
- **Treating a creative P1 audit item as a mechanical fix.** "Thread X through" / "make Y feel like Z" / "section reads as generic" require `--restructure`, not decorative patches. The documented v2.0 failure: gluing zigzag fragments + corner dots onto generic sections after an audit asked to rebuild them. If you find yourself adding decorative SVG elements without changing the section's composition, you are in the wrong mode — stop and propose `--restructure`.
- **Auto-vending an animation in mechanical mode.** Phase 2 item 7 flags a residual. Apply chosen catalog motion only as part of the authorized restructure or build.
