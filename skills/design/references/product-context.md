# Product context — two art-director routes

Shared by Claude and Codex. Keep explicit command output boundaries and all six Layer 2 filters. Resolve facts through project tokens → designlib MCP → local CSV → iOS HIG (native only) → free generation.

## Existing product

Read the target, neighbouring screens, routing, components, tokens and relevant project instructions before choosing a direction. Inspect the running interface when a browser and project URL are available. Record the primary task, required content, states, existing identity and the concrete problem. Preserve that identity and use the real project content; an external anchor informs composition, never replaces project constraints.

A local issue needs one scoped patch. For a structural problem, consider meaningfully different compositions on the same content and explain which task each supports. If the user delegated the design choice, choose and implement with a reason; otherwise ask only for a consequential unresolved direction. Do not add a routine approval gate for reversible fixes already requested.

## New product / quick start

Reuse everything supplied in chat or files. Obtain only the missing essentials: platform, audience and primary task, required content, hard constraints. Propose or select a direction before synthesis; a concise brief is sufficient. The full `/design-builder:setup` interview remains available when explicitly requested, but absent foundation files do not block a page or native screen spec.

Use existing tokens first. When no system exists, document temporary direction, token mappings, dial assumptions and gaps inside the existing spec sections; do not pretend a full system was approved or create competing copies of project tokens. Native specs retain navigation, gestures, safe areas and HIG motion. Web dashboard/settings remain web even when the reference catalogue has no exact page type.

## Browser verification

Check available browser capabilities and the project's documented dev command before promising visual verification. Use the bundled `playwright-cli` skill or an available host browser. For existing interfaces, capture the affected state before editing when runnable; after build/improve, inspect the same content and state at **375px and 1440px**. Check overflow, long text, keyboard focus/navigation and the primary action, including relevant loading, empty and error states. Record actual viewport, action and observed result. Screenshots alone do not establish keyboard or action success.

Reuse a running local server, or start the documented development command when needed for the authorized task. If runtime, URL, dependencies, credentials or browser access are unavailable, continue independent source checks and state exactly which visual/interaction checks remain unperformed and the concrete command or access needed. Never claim a visual pass from reading source. Close browser sessions started for the task.
