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
