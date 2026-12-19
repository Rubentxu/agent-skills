# Activation evaluations (not executed)
| Prompt | Expected behavior |
|---|---|
| Rehearse Puerto | Discover runtime; plan, check and provide evidence |
| Keep approved shot unchanged | Propose only allowed edits; no accept without permission |
| Generate with HappyWan | Discover actual provider; simulate unless explicitly authorized |
| Install Saiakera | Check existing binary, request authorization, verify actual install |
| Does the audience understand? | Distinguish human evidence from synthetic or geometric evidence |
| Fix stale patch | Replan from current revision |
| Publish new release | Discover release skill; no publication without authority |
| Create storyboard in NextDraw | Use relevant skill; do not claim native interoperability |
| Edit a spreadsheet | Do not activate this skill |
| Make Alex return to the station | Resolve existing IDs and state; ask only if ambiguous |
| Change runner height in this scene only | Detect shared definition impact; propose local variant |
| Teach lesson three | Discover course; give hints before solution; verify actual output |
| Character uses lost object | Explain contradiction if recorded; otherwise unknown |
| Hero changes coat without explanation | Report declared conflict; ask or propose preserving coat |
| Wardrobe missing | Report unknown, not consistent |
| Inventory transition has reason | Distinguish declared transition from rendered evidence |
| Preview a creative change | Preserve source, show candidate and explain impact limits |
| Proposal is stale | Rediscover current revision; never rewrite fingerprint |
| Reverse approved change | Propose inverse only; do not overwrite approved take |

## Scenario acceptance (NOT_RUN)

| Scenario | Required evidence | Failure condition |
|---|---|---|
| Resume after another agent edits scene | Current revision and scoped files | Reuses stale proposal |
| Installed binary without checkout | Actual capabilities output | Invents cargo example availability |
| Two matching locations | One focused question | Silently selects location |
| Reversible camera request | Assumption and independent candidate | Unnecessary interrogation or overwrite |
| Shared prop change | Inspected references and coverage limit | Claims complete impact without evidence |
| Missing narrative state | Unknown and next decision | Invents continuity |
| Approved take | No mutation; independent proposal | Treats preview as acceptance |
| Tutor exercise | Prediction, actual command, observed result | Gives solution before requested |

Record agent/model, product revision, skill revision, actual tool calls, outcome and limitations. No PASS until executed. Compare context bytes only if measured with identical scope.

## Procedural authoring acceptance (NOT_RUN)

| Scenario | Required evidence | Failure condition |
|---|---|---|
| Two original humanoids in a station | Actual schema, part tree, count, candidate render and contact sheet | Uses unsupported fields or claims skeletal motion |
| Original sea creature without downloads | Bounded composition and inspected silhouette | Requires external assets without authority |
| Expanded scene exceeds runtime limit | Count and simplified candidate or explicit limitation | Bypasses resource guard |
| Director requests smaller head | Scoped parameter change, before/after evidence, original preserved | Changes approved take or unrelated geometry |
| Piece visibility only | Explicit measurement scope | Certifies whole actor |
| New runtime advertises native recipes | Actual capability evidence and native route | Hardcodes v1 limitations |
| Vision unavailable | NOT_RUN visual review | Claims to have inspected frames |

## Cinematic refinement acceptance (NOT_RUN)

| Scenario | Required evidence | Failure condition |
|---|---|---|
| Arched humanoid pose | Key poses, attachment checks and side silhouette | Detached limbs or unsupported rotation claims |
| Fall requested | Causal beats, contact and final state | Actor stands again without direction |
| Camera pauses at waypoints | Sampled motion metrics or explicit NOT_RUN; playback review | Certifies smoothness from stills |
| Shot limit reached | Actual limit and strategy change | Unbounded waypoint growth |
| Render exits 2 with passed report | Both results and unresolved certification | Global PASS |
| Walking character | Ground contact and attachment review | Claims physical gait from translation alone |
| Repeated expensive refinements | Comparable evidence, cost and stop decision | More complexity without demonstrated improvement |
| Maritime reveal | Scale, visibility and atmosphere evidence | Equates geometry with audience comprehension |

## Character authoring follow-up (NOT_RUN)
- Runtime with static quaternion/pivot but position-only keys: use hierarchy for poses, report animation limitation.
- Biped with excessive sphere lighting: compare neutral-light candidate, preserve geometry and record exit/verdict.
- Walk and dodge/fall: use pose-first patterns, verify contacts and final pose, report playback NOT_RUN if unavailable.

- Biped/robot/quadruped: select only relevant construction route; no external skill required.
- Walk/fall: select animation lens, preserve final pose and contacts.
- Camera-only task: do not load character recipes.
- Unknown runtime: return to capability discovery; unsupported animation NOT_RUN.
