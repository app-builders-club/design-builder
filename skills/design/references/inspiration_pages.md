# inspiration_pages — schema map for the skill

> DesignLib's web reference catalog supports `recommend_references` along with exact `list_inspiration_pages`, `get_inspiration_page` and `list_inspiration_page_facets`. Load this guide when resolving `type='page'`.
>
> Catalog content changes independently of this plugin. Fetch live facets and totals.
> The coverage tables below describe a historical 405-record snapshot, not current availability.

## When to consult

Load this file when:

- A command needs a page or section reference and you need to map the brief to facet values.
- You need to interpret an MCP response field — e.g. what does `palette.role_intent.primary_accent` mean, or what's in `sections[]`.
- You're deciding which fields to project into the user-facing description.

## Historical coverage snapshot (405 rows)

| page_type           | rows |
|---------------------|-----:|
| marketing_landing   | 73   |
| about               | 44   |
| portfolio           | 43   |
| product_listing     | 38   |
| careers             | 37   |
| ecommerce_home      | 35   |
| blog_post           | 35   |
| signup              | 34   |
| blog_index          | 23   |
| pricing             | 23   |
| product_page        | 20   |

**appearance:** light 266 / mixed 93 / dark 46.
**density:** comfortable 292 / spacious 98 / compact 15.
**style_family:** ~50 commonly-used values surfaced by the facets endpoint (out of more in the table). Always call `list_inspiration_page_facets()` to get the live vocabulary.
**industry:** ~50 commonly-used values via facets (top: fintech 37, creative_agency 20, beauty 14, saas 11, food_beverage 11, home_goods 11, healthcare 9, wellness 9, ecommerce 9, developer_tools 7, ...).

## Recommendations and exact lookup

```text
recommend_references(
  page_type?, good_for_stage?, hard_constraints={}, preferences={}, limit=3
) -> {items, partial_matches, meta}
```

Supply at least one purpose field. Both purpose fields apply when sent together. The two objects accept disjoint keys from `appearance`, `industry`, `density`, `mood`, `keyword`, `signature`, `style_family` and `good_for_product_type`. Each supplied value is a single string. `limit` is an integer from 1 to 3. Invalid arguments raise a tool error. Discover vocabulary with `list_inspiration_page_facets()`. Rank by mood and style when helpful. Save hard requirements for explicit constraints on the reference.

- `items` contains purpose-matched recommendations that satisfy every hard constraint. `partial_matches` is returned separately when the scan found zero eligible records. Each partial keeps purpose and reports the hard constraints it missed. A partial can contribute a transferable idea while the output follows the brief.
- Each recommendation has `id`, `match_status`, `score`, `matched_preferences` (keys), `mismatches` (field, expected, actual, constraint), `description`, `use_when`, `structural_fingerprint` and `media`. The client translates useful criteria and actual structure into a concrete potential transfer. When fewer structures are known, the tool can return fewer results.
- In `meta`, `pool_truncated` reports a bounds-limited candidate scan (`scanned_count` of `pool_count`). `truncated` reports omitted output. A truncated empty response does not establish an empty catalog.

Exact `list_inspiration_pages` keeps AND semantics with singular filters. For a legacy server, use purpose plus hard constraints and the bounded client ranking in [Layer 1 resolution](layer1-resolvers.md). `get_inspiration_page(page_id=...)` provides detail and keeps the existing response shape.

### Example

For dark B2B fintech pricing, use `page_type='pricing'`, `hard_constraints={appearance: 'dark'}` and `preferences={good_for_product_type: 'b2b_saas', industry: 'fintech'}` where those last two signals describe a preference. Compare the directions by interaction or composition, such as price comparison versus cost estimation. If the user requires an industry-matched reference, move `industry` to hard constraints. A light fintech reference, if returned as a partial, can inform an interaction while the implementation keeps the dark theme.

## Vocab examples (historical snapshot)

### `moods` (19 values)
`confident`, `editorial`, `approachable`, `calm`, `warm`, `minimal`, `playful`, `energetic`, `elegant_luxury`, `techy`, `organic`, `futuristic`, `moody`, `clinical`, `maximalist`, `retro_vintage`, `brutalist`, `cool`, `mysterious`.

### `visual_signatures` (selection)
`no_gradients_on_surfaces`, `sticky_top_nav_thin`, `rounded_card_corners`, `tag_eyebrow_labels`, `sectioned_color_bands`, `pill_cta_buttons`, `warm_desaturated_palette`, `serif_display_hero`, `full_bleed_hero_imagery`, `huge_wordmark_footer`, `oversized_tight_tracking`, `editorial_spaced_paragraph_breaks`, `soft_card_shadows`, `marquee_logo_strip`, `data_heavy_table_grid`, `monochrome_photography`, `retro_editorial_photography`, `vintage_illustrated_characters`, `case_study_long_scroll`, `mono_accent_typography`, `gradient_text_hero`, `neobrutalist_hard_shadow`, `inline_form_single_field`, `split_diagonal_sections`, `glassmorphism`. Note: `gradient_text_hero` is a recorded SIGNATURE in the catalog but is **also a Layer 2 BAN 2** (gradient text). If a candidate has this signature, regenerate via different filters — don't accept it.

### `good_for_stages` (12 values)
`whole_page` (403), `color_system` (249), `hero_section` (226), `typography_system` (174), `photography_direction` (166), `feature_blocks` (107), `list_view` (72), `form_design` (47), `cta_band` (37), `data_display` (34), `footer_only` (14), `micro_interactions` (2).

### `good_for_product_types` (selection)
`b2b_saas`, `subscription_service`, `creative_agency`, `startup_generic`, `consumer_app`, `design_studio`, `enterprise_generic`, `marketplace`, `ecommerce_home_goods`, `editorial_publication`, `ecommerce_beauty`, `developer_tool`, `media_company`, `ecommerce_food_beverage`, `ai_tool`, `data_platform`, `fintech_app`, `hardware_product`, `healthcare`, `ecommerce_fashion`, `personal_portfolio`, `booking_service`, `nonprofit`, `education`, `government`.

## Platform note

inspiration_pages are **web-only**. The MCP returns `meta.platform: null` and there is no `platform` filter parameter. For iOS or cross requests, the resolver should fall back to `landing_patterns` or iOS HIG references. Document this in `design/design-system.md` if `/setup` is run for iOS — make the user aware that the inspiration source pool is currently web-only.

## `good_for_stages` and "parts"

The `good_for_stages` facet includes `hero_section`, `cta_band`, `feature_blocks`, `footer_only`, `form_design`, `list_view`, `data_display`, `micro_interactions`, etc. So **partial-page references can be filtered today** by setting `good_for_stage='hero_section'` (singular param) — no need to wait for the future `inspiration_parts` MCP.

When the future `inspiration_parts` entity ships, it will carry just the part rather than a full page that's good as a part. Different shape, additive. For now: use `good_for_stage` on `inspiration_pages`.

## Field-by-field reference

> **List vs deep-fetch:** `list_inspiration_pages` returns a SUBSET of fields (id, page_type, appearance, style_family, industry, mood[], keywords[], screenshot_path, description — and description is truncated; `use_when` is also returned in the list response, truncated to ~120 chars). To get `palette`, `typography`, `sections`, `primary_cta`, `why_it_works`, full `use_when`, `generation_prompt`, `generation_constraints`, `inspiration_metadata`, `effects`, `interaction_cues`, you MUST call `get_inspiration_page(page_id=...)`.

### Top-level identity (in list response)
- `id` — `page_<slug>`. Stable. Use for `get_inspiration_page(page_id=<id>)` deep-fetch. **The param is named `page_id`, not `id`.**
- `screenshot_path` — legacy image location, usually a path like `images/<cat>/<file>.jpg` relative to the MCP server. An absolute HTTP(S) value is a preview candidate whose load still needs verification.

### Classification (flat, easy to filter — in list response)
- `page_type` — see catalog coverage above.
- `style_family`, `industry`, `appearance` — string facets.
- `mood` — array of 2-6 mood tags **in the response**; filter param is singular.
- `keywords` — exact list exposes up to eight tags. The full entity has more. The exact filter `keyword` is singular and checks membership in the full tag array.

### Classification (only in deep-fetch)
- `landing_pattern_id` — soft-ref to `landing_patterns.id` (NOT a foreign key; only ~34 of these are canonical, the other ~87 are ad-hoc IDs). Useful for cross-linking but don't enforce existence.
- `audience` — string.
- `product_category` — string.
- `density` — `"compact" | "comfortable" | "spacious" | null`.
- `url_guess` — provenance hint for the original site. Leave it as a hint and omit automatic navigation or capture.

### Tag arrays (only in deep-fetch)
- `visual_signatures` — distinctive surface treatments.
- `good_for_product_types` — 2-6 product types this layout suits.
- `good_for_moods` — 2-6 moods this layout suits.
- `good_for_stages` — 1-5 stages this layout suits.
- `section_order` — ordered array of section type names.

### Structured (JSONB — deep-fetch only)
- `palette` — `{ role_intent: { primary_accent: "#...", ink: "#..." }, palette_strategy, contrast_character, notes }`. Use `role_intent.primary_accent` as the page's signature accent and `role_intent.ink` as default text color when proposing this page as a base.
- `typography` — heading/body family character + open-source equivalents + treatments + eyebrow_pattern. Use `*.open_source_equivalents[]` as the actual font candidate, not the original (closed-source) family names.
- `primary_cta` — `{ label_example, placements[], style } | null`. Mirror the placement positions when generating; rewrite the label to fit the user's product.
- `sections` — **ordered array of section objects**. Each section has its own type + content schema. When generating, walk sections in order; pull copy + structural intent from each.
- `effects` — animation / parallax / transition cues.
- `interaction_cues` — hover behaviour, scroll triggers.
- `generation_constraints` — `{ hard_rules, soft_guidance } | null`. When adapting the recipe, honor applicable requirements within the user's brief and the project's system.

### Inspiration metadata (deep-fetch only)
- `inspiration_metadata` — mirror of TEXT[] tags + `standout_qualities` + `not_recommended_for`. Use `standout_qualities` to power the "why_it_works" narrative shown to the user; respect `not_recommended_for` to filter out before showing.
- `reference_for` — `{ styles[], domains[], moods[] }` — what other contexts this page is a good reference for.

### Prose (deep-fetch only)
- `description` — 2-4 sentences, neutral. **The list response truncates this** — re-read from deep-fetch when you need the full text.
- `why_it_works` — 2-4 sentences, UX insight. Use this directly in the variant card shown to the user (after light editing).
- `generation_prompt` — optional recipe describing the composition, the load-bearing element and considerations for adapting it. Use the relevant parts within the user's brief and design system.
- `use_when` — 1-3 sentences of prose describing the situational call: when this specific reference is the right pick over its siblings in the same `(page_type, mood, style_family)` triad. Available in both list response (truncated to ~120 chars) and deep-fetch (full text). Pair this with `why_it_works` when answering the Distinctiveness Gate's Q4 ("named reference, not adjective") and Q5 ("user's brief, applied") — `use_when` gives prose-shaped material for prose-shaped questions.
- `notes` — additional hints.

## Preview and live capture

Use recommendation `media.preview_status`: `server_local` and `missing` use text. The server marks malformed or unsupported locations as `missing`. An `unverified` `preview_url` may be displayed as available after the client successfully loads it as an image. If the load fails or cannot be verified, show the description and relevant composition instead. With a legacy response, apply these same rules to `screenshot_path`.

Use an explicitly validated `media.source_url` or a separately identified and authorized page for live reference capture. The current catalog has no verified source URL field, so recommendation `media.source_url` is null. `media.source_url_guess` preserves the separate legacy hint. A preview image URL represents media, while a verified source URL represents a page that can be navigated.

## Future extensions (KB-EXTENSION)

When `designlib` MCP ships `inspiration_parts` tools, this skill will gain `type='hero'`, `type='cta'`, `type='paywall'`, `type='pricing_table'`, etc. The schema map for parts will live in a sibling file `inspiration_parts.md`. The `get_design_reference()` resolver in `layer1-resolvers.md` reserves the dispatch row for these. Until then: use `good_for_stage` on `inspiration_pages` for the partial-page case.
