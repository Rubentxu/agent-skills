# Capability routing

Discover the actual runtime, not a remembered version. Prefer installed CLI for ordinary work; use MCP only for tools advertised by tools/list. Use source-only cargo example only when the checkout contains it and Rust is available. Do not install without authority.

| Intent | Route |
|---|---|
| Runtime discovery | version --json, capabilities --json, doctor --json if advertised; help/schema fallback |
| First project | init/demo if advertised; inspect actual help for arguments |
| Puerto | inspect, plan, check, diagnose, lab, guide |
| Film continuity | film, frame, repair, check-film |
| Rehearsal | modules with actual supported options |
| Context / composition | experimental cinematic_project example, if present |
| Declared narrative continuity | experimental --continuity, if present |
| Reversible proposals | experimental --propose / --preview-proposal / --reverse-proposal, if present |
| Approved takes | actual takes/open-take/accept/select contracts; explicit authority for mutations |

Do not advertise experimental commands as installed CLI or MCP tools. A missing capability is NOT_RUN with reason, not permission to invent a command. Validate candidate documents with the engine; preview alone does not establish correctness. For output paths use new destinations and avoid shell redirection to existing files.

Native route takes precedence when capabilities advertises cinematic: use `saiakera cinematic` with the same composition arguments or --context, --continuity, --propose, --preview-proposal, --reverse-proposal. `saiakera cinematic --academy NEW_DIR` extracts the course with its docs/examples/action-cinema layout; work from NEW_DIR. No Rust or checkout needed for a binary containing this feature. Older binaries retain the source-example fallback. Do not assume MCP parity or a published release. Verify actual runtime and outputs.

For procedural assets, discover native recipe and articulation support first. If absent, use [procedural modeling](procedural-modeling.md) with the actual instance schema. Never advertise authoring recipes as native commands.
