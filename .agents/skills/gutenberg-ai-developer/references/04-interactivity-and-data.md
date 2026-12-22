# Interactivity, data, and REST integration

Use this reference when a block needs frontend behavior or live WordPress data.

## 1. Choose the right data mechanism

- **Static attributes:** values an editor sets and saves with the post.
- **InnerBlocks:** structured content composed from child blocks.
- **Core data / `@wordpress/data`:** editor-side WordPress entities and stores through documented selectors/actions.
- **REST API:** server data and mutations that need a defined endpoint, validation, permissions, or external consumers.
- **Dynamic PHP rendering:** frontend output requiring server context, permission-aware data, or runtime queries.
- **Block Bindings API:** connect supported Core block attributes to data sources when the target WordPress release supports the required source/attribute.
- **Interactivity API:** interactive frontend state and actions that should integrate with WordPress's server-rendered block architecture.

Do not fetch the same data independently in multiple layers. Define a clear source of truth and error/loading/empty states.

## 2. Interactivity API

The Interactivity API was introduced in WordPress 6.5 and is included in Core from that release. Verify the target release and the current official API before using it. For suitable new blocks, inspect the official interactive template provided by `@wordpress/create-block`; it commonly demonstrates `data-wp-*` directives, `viewScriptModule`, and server-rendered markup.

Typical concepts:

- `store()` for namespaced state, actions, callbacks, and derived state.
- `data-wp-interactive` to identify an interactive namespace/context.
- `data-wp-context` to provide local contextual data.
- `data-wp-on--...` and related directives for events.
- `data-wp-bind--...` for reactive attributes.
- `data-wp-text` for safe text updates.

Use the exact directive syntax and script-module registration from the version-specific handbook. Do not guess directives or import paths. Keep server-rendered HTML useful when JavaScript has not loaded, where the feature allows progressive enhancement. Make state per instance/context where required; avoid global state collisions across multiple block instances.

## 3. Block Bindings API

The Block Bindings API is available from WordPress 6.5. It binds supported block attributes to registered data sources. The exact supported Core block attributes and registration APIs can evolve. Check the current compatibility table before designing a solution; do not imply that every Core block or attribute can be bound.

Use built-in sources such as post meta or post data where appropriate. For a custom source:

- Register server-side behavior and permissions correctly.
- Provide editor-side UI only if needed.
- Validate source arguments and avoid exposing sensitive information.
- Test both editor values and frontend rendered markup.

## 4. REST API

For custom REST routes:

- Use a unique namespace and versioned route structure where appropriate.
- Define `permission_callback`; public read endpoints can return true only when the data is genuinely public.
- Validate and sanitize every argument.
- Use capabilities for authorization and return useful `WP_Error`/REST errors.
- Avoid leaking protected post meta or user information.
- Use `@wordpress/api-fetch` and the project's standard nonce middleware when calling WordPress REST from the editor.
- Handle loading, empty, unauthorized, network error, and stale data states in the UI.

For remote APIs, prefer a server-side proxy/integration when secrets, auth, CORS, rate-limits, or caching are involved. Never ship API secrets in editor/frontend JavaScript.

## 5. Data store guidance

Use public WordPress data APIs. Do not rely on private/internal store names or undocumented selectors. Avoid excessive subscriptions and selectors in render paths. Use stable selectors, avoid repeated fetching, and clean up subscriptions/effects when necessary.

## 6. Interaction quality

- Provide visible feedback for success/failure and pending actions.
- Prevent accidental double submission where relevant.
- Preserve keyboard support and visible focus.
- Use correct button/link semantics.
- Ensure interactive content does not require pointer hover.
- Respect reduced motion.
- Test with multiple instances of the same block on one page.
