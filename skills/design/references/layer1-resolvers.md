# Layer 1 resolvers — `get_design_reference()`

> What this is: the typed contract for resolving design facts (palettes, fonts, pages, etc.) through Layer 1. Every command in `commands/` calls into this resolver instead of going to MCP / CSV / HIG directly. The resolver enforces the fixed source order; commands stay agnostic of where facts came from.

## The resolver call

```
get_design_reference(
  type:   'page' | 'animation' | 'palette' | 'style' | 'font_pair' | 'icon'
        | 'landing_pattern' | 'chart_type' | 'domain'
        # future, KB-EXTENSION:
        | 'hero' | 'cta' | 'paywall' | 'pricing_table',
  filters: object,           # see "Filter shape" below
  limit:   number = 3,
  include_screenshot: bool = true
) → DesignReference[]
```

### `DesignReference` (normalised return shape)

Common shape over all source entities. Commands work with this; they never deal with raw MCP shapes.

```
{
  id:              string,         # entity ID from source (e.g. "page_xyz", "pal_001")
  type:            string,         # echoes the input type
  title:           string,         # short human label (derive from id slug or industry+style)
  description:     string,         # 2-4 sentence neutral description (truncated in list, full in deep-fetch)
  why_it_works:    string,         # 2-4 sentence UX insight (only after deep-fetch for type='page')
  screenshot_url?: string,         # usable image observed by this client
  media?:          object,         # page preview candidate and source provenance
  source:          string,         # 'designlib_mcp' | 'landing_pattern_fallback' | 'csv' | 'hig' | 'free' | 'project_tokens'
  raw:             object          # original entity JSON for deep use; do not project to user
}
```

**Page references:** the resolver prefers short recommendations. The caller deep-fetches chosen IDs via `get_inspiration_page(page_id=<id>)` for the palette, typography, sections and generation guidance. The legacy compatibility branch deep-fetches a bounded comparison set when summaries lack structural evidence. The resolver surfaces partial matches and search limitations separately from its usable reference array.

## Resolution order (strict, do not reorder)

```
1. project tokens     (only for type ∈ {palette, font_pair} when caller explicitly wants them)
1a. Native short-circuit (type='page' + native target → skip web page catalog; use landing_patterns/HIG)
2. designlib MCP      (primary source for most types; SINGULAR filter values per call)
2b. landing_pattern fallback (types and purposes it actually supports)
3. local CSV          (BM25 over skills/design/data/, for types present in CSV)
4. iOS HIG            (only when filters.platform == 'ios')
5. free generation    (last resort, mark source='free' and pass through Layer 2 filters)
```

### Pseudocode

This is a workflow illustration, not callable code. Before any MCP step, check that the tool exists and the connection is usable; on absence/auth failure skip ALL remote fallbacks, including landing_patterns, and continue locally. Use the actual tool schema and unwrap MCP structuredContent/text before reading items.

```
def get_design_reference(type, filters, limit=3):
    # 1. project tokens — narrow case
    if type in ('palette', 'font_pair') and project_has_tokens():
        if caller_wants_existing(filters):
            return project_tokens_as_reference()

    # A page lookup owns its purpose, transport fallbacks and hard constraints.
    if type == 'page':
        return resolve_page_reference(filters, limit)

    # 2. designlib MCP — call with SINGULAR filter values (one mood, one signature, one keyword)
    mcp_tool = MCP_TOOL_MAP[type]
    if mcp_tool is not None:
        response = mcp_tool(**select_singular(filters), limit=limit)
        # response shape: { items: [...], total_count, limit, offset, meta }
        items = response.get('items', [])
        if items:
            return [normalize(r, source='designlib_mcp') for r in items]

    # 3. local CSV
    if type in CSV_TYPES:
        csv_results = bm25_search(type, filters, limit=limit)
        if csv_results:
            return [normalize(r, source='csv') for r in csv_results]

    # 4. iOS HIG
    if filters.get('platform') == 'ios':
        hig = read_hig_refs(type, filters, limit=limit)
        if hig:
            return [normalize(r, source='hig') for r in hig]

    # 5. free generation
    return free_generate(type, filters, limit=limit, source='free')
```

### Page and section recommendations

1. **Choose purpose and preserve context.** An existing web product supplies its patterns, components and tokens first. A recognized catalog `page_type` targets whole pages. A facet-supported `good_for_stage` targets a section, with `page_type` added only if both are necessary. A web dashboard, settings or workflow outside the page catalog stays web. Use its neighboring screens and local application or UX guidance first. If a compatible section analog adds value, use its stage and label what can transfer. Native targets and unresolved cross-platform references use compatible landing patterns or HIG.
2. **Map features to facets.** Find values with `list_inspiration_page_facets` when available. Use `hard_constraints` for conditions the brief requires the *reference* to meet. Use `preferences` for signals that help rank, such as mood, product type and industry unless the user made them mandatory. Existing output constraints such as tokenized dark mode always apply to the design. A useful analog may illustrate a transferable interaction while its own theme differs.
3. **Use the companion tool when advertised.** Call `recommend_references(page_type?, good_for_stage?, hard_constraints, preferences, limit)`; send only catalog criteria. Consume `items` and show `partial_matches` separately with their hard mismatches. If the bounded pool or response is truncated, label the search incomplete. An empty, complete `items` array means zero eligible matches for that purpose and those requirements. A valid empty response goes to contextual fallbacks, without repeating the same broad lookup in the legacy tool.
4. **Use exact list for a legacy server.** If only the recommendation tool is absent or the server returns method-not-found, call `list_inspiration_pages` with purpose plus `hard_constraints`, and use the bounded fallback below. If the server is unreachable or unauthorized, skip remote fallbacks. A malformed response, failure or loss of pagination progress is incomplete evidence. Correct invalid arguments using the live schema before interpreting the result.
5. **Continue from available evidence.** Fall back to compatible landing patterns if available and relevant, then applicable local CSV guidance, HIG for native or scoped free generation. Any source unable to verify a hard reference requirement may serve as guidance only. Preserve the requirement in the output and disclose the catalog gap briefly.

#### Bounded legacy fallback

1. Request up to 12 exact-list rows at a time with `offset=0`, then the next offset. Scan at most 48 rows. Retain each new ID and read both `total_count` and `meta.truncated`.
2. Feed each unwrapped response to `python3 "$DESIGN_BUILDER_ROOT/skills/design/scripts/reference_fallback.py" advance` as JSON on stdin. Input fields are `response`, `offset`, `seen_ids`, `scan_limit` (48) and optional `expected_total` (the first returned total on later requests). Append returned `items`, and request at most `min(12, 48 - next_offset)` when `status='more'`. The offset advances by the length actually received. A zero-length page with an expected remainder, repeats without progress, inconsistent totals or the scan cap produce `status='incomplete'`. An empty initial page with total zero and no truncation is complete.
3. Prioritize shortlist candidates with visible preference matches. Visible summary fields include appearance, industry, mood, style family and a limited keyword list. Other missing facets are unknown. Prefer structurally varied descriptions and spread ties across the returned pool. Deep-fetch at most nine shortlisted IDs via `get_inspiration_page(page_id=...)`, retaining their exact-list summaries when detail is unavailable. This comparison budget limits any claim about the best available reference.
4. Feed `records` (details or retained summaries), `preferences` and `limit` (1–3) to the same script with `select`. It ranks by known preference matches and uses ordered sections and structural cues to select up to three different candidates. Keep the original records keyed by the selected IDs. A missing detail or a structure marked unknown means there is insufficient evidence for that candidate's composition. Report incomplete search when it matters. Keep the structured references that were actually returned and continue locally if they cannot anchor the requested work.

### Multi-value filters (singular at MCP, multi-call at resolver)

Most MCP filters take a SINGLE string. To filter by multiple moods or multiple signatures:

```
def get_design_reference_multi(type, filters_with_lists, limit=3):
    # filters_with_lists allows e.g. moods=['warm','editorial']
    moods = filters_with_lists.pop('moods', [None])
    signatures = filters_with_lists.pop('signatures', [None])
    seen = {}
    for mood in moods:
        for sig in signatures:
            f = {**filters_with_lists}
            if mood: f['mood'] = mood
            if sig: f['signature'] = sig
            for ref in get_design_reference(type, f, limit=limit):
                seen.setdefault(ref['id'], ref)
    return list(seen.values())[:limit]
```

This pattern is for exact singular-argument lookups. For conflicting optional moods in page recommendations, select the most relevant one for the current direction or run different directions independently.

## `MCP_TOOL_MAP`

| `type`              | MCP tool                                              | Notes                                              |
|---------------------|-------------------------------------------------------|----------------------------------------------------|
| `'page'`            | `mcp__designlib__recommend_references`               | Legacy exact `list_inspiration_pages` and detail `get_inspiration_page(page_id=...)`. **Web-only**. |
| `'animation'`       | `mcp__designlib__list_animations`                     | Plus `mcp__designlib__get_animation(animation_id=...)` for deep-fetch by ID. **Web/React-only** (iOS/Vue/vanilla → resolver returns `[]`, no fallback). Catalog size changes; verbatim TSX in `prompt_text`. See `references/animations.md`. |
| `'palette'`         | `mcp__designlib__list_palettes`                       | -                                                  |
| `'style'`           | `mcp__designlib__list_styles`                         | -                                                  |
| `'font_pair'`       | `mcp__designlib__list_font_pairs`                     | -                                                  |
| `'icon'`            | `mcp__designlib__list_icons`                          | -                                                  |
| `'landing_pattern'` | `mcp__designlib__list_landing_patterns`               | Also reused by step 2b as fallback for `type='page'` |
| `'chart_type'`      | `mcp__designlib__list_chart_types`                    | -                                                  |
| `'domain'`          | `mcp__designlib__list_domains`                        | -                                                  |

### Future entries (KB-EXTENSION — not yet served by MCP)

| `type`             | MCP tool (when shipped)                                |
|--------------------|--------------------------------------------------------|
| `'hero'`           | `mcp__designlib__list_inspiration_parts(part='hero')`  |
| `'cta'`            | `mcp__designlib__list_inspiration_parts(part='cta')`   |
| `'paywall'`        | `mcp__designlib__list_inspiration_parts(part='paywall')` |
| `'pricing_table'`  | `mcp__designlib__list_inspiration_parts(part='pricing_table')` |

When these arrive, add the rows above without touching command code — commands already pass `type` through opaquely. Until then: filter `inspiration_pages` by `good_for_stage='hero_section' | 'cta_band' | 'feature_blocks' | 'form_design' | 'list_view' | 'data_display' | 'footer_only'` for the partial-page case.

<!-- KB-EXTENSION: add new resolver type here -->

## Filter shape (per `type`)

### Common (any `type`)
- `industry?: string`
- `mood?: string` — **single value**. To filter by N moods, call resolver N times and dedupe by `id` (or use `get_design_reference_multi`).
- `style_family?: string`
- `audience?: string`
- `appearance?: 'light' | 'dark' | 'mixed'`
- `platform?: 'web' | 'ios' | 'cross'`

### `type='page'` (web)

Pass `platform: 'web'`, `page_type?` and/or `good_for_stage?`, plus `hard_constraints` and `preferences`. The query to the catalog requires at least one of the purpose fields; an off-list page can resolve in context without calling the catalog. Keep the two sets of constraint keys disjoint. Each supports singular `appearance`, `industry`, `density`, `mood`, `keyword`, `signature`, `style_family` and `good_for_product_type`. See [catalog and wire contract](inspiration_pages.md).

### `type='animation'` (additions)

All filter values are **single strings** (multi-value = multi-call + dedupe by `id`).

- `category?: 'background' | 'hero' | 'loader' | 'text_effect' | 'element' | 'cursor_effect' | 'overlay' | 'decoration'` — closed vocab.
- `framework?: 'react' | 'vanilla_html'` — closed vocab. Default `react` (catalog is 120/120 React today).
- `interactivity?: 'static' | 'hover' | 'click' | 'cursor_track' | 'scroll' | 'mount_only'` — closed vocab.
- `complexity?: 'light' | 'medium' | 'heavy'` — closed vocab. Map from `MOTION_INTENSITY` (1-4 → light, 5-7 → medium, 8-10 → heavy).
- `style_tag?: string` — open vocab (e.g. `dark`, `minimal`, `3d`, `gradient`, `glass`). See `references/animations.md` for the live values + mood→style_tag map.
- `placement?: string` — open vocab (e.g. `hero`, `background`, `inline`, `fullscreen`).
- `use_when?: string` — open vocab situational tags (e.g. `dark_landing_page`, `product_showcase`, `interactive_demo`).
- `library?: string` — open vocab npm package name (`framer-motion`, `three`, `gsap`, ...).
- `keyword?: string` — open vocab; free-form BM25-style narrowing.

Animations are React-only — the resolver returns `[]` for iOS / cross / Vue / static-HTML callers without invoking MCP. There is no fallback (no CSV / HIG / free-generation path for animations); callers should skip the integration phase entirely on `[]`. See `references/animations.md` for vocab + field semantics.

### `type='palette'` (additions)
- `palette_strategy?: string`
- `contrast_character?: string`

### Other types
Inherit only the common filters unless documented otherwise in the corresponding reference (`designlib-mcp.md`, etc.).

## How commands call this

Commands in `commands/` invoke the resolver by stating intent in the command body, not by calling tools directly. Example phrasing inside `commands/design_page.md`:

> Resolve dark pricing reference candidates via `get_design_reference(type='page', filters={platform: 'web', page_type: 'pricing', hard_constraints: {appearance: 'dark'}, preferences: {industry: 'fintech', good_for_product_type: 'b2b_saas'}}, limit=3)`. Show up to three grounded cards. For a chosen catalog reference fetch detail via `get_inspiration_page(page_id=picked.id)`.

The skill (`SKILL.md`) holds the operational definition of `get_design_reference()`; commands assume it works.

## Logging

Always include `source` from the result in any `Next:` block or report you emit, so the user can see when the fallback fired:

> "The web dashboard has no direct page category in DesignLib. The plan follows the project's reporting and settings screens with local UX guidance."

## Layer 2 still applies

The resolver returns candidates. Whatever you do with them, **the candidate output of the command must still pass through all 6 Layer 2 filters** (Design Direction, Dials, Aesthetics, Anti-Patterns, Distinctiveness Gate, Output Rules) before emit. The resolver supplies facts; filters gate output. Don't conflate them.

## VARIANCE-driven structural axis (mandatory at high VARIANCE)

When `VARIANCE >= 7` or the system specifies a layout posture, anchor the design in a structural choice. Send a relevant, facet-supported `signature` preference or a purposeful `good_for_stage` query when it helps. When the catalog lacks a matching facet, compare actual compositions or develop the structure from the brief during Layer 2. Preserve an explicit user requirement for unconventional structure in the output and use a hard signature only when it accurately expresses a reference requirement.

## Per-section anchor pattern

For `/design_page`, resolve a section reference where the anchor's page-level composition leaves a consequential question open. For `/improve --restructure`, scope the lookup to the section being changed:

```python
for section in deep_fetched_page.sections:
    stage = map_section_to_good_for_stage(section)
    section_anchors = get_design_reference(
        type='page',
        filters={'platform': 'web', 'good_for_stage': stage,
                 'preferences': {'mood': system.mood, 'appearance': system.appearance}},
        limit=2
    )
    if section_anchors:
        deep_fetch(section_anchors[0])  # capture composition language
```

Use a mapped stage only when the facet exists. For an unmapped section, ground the composition in the primary reference, neighboring project screens or local guidance and indicate the gap.
