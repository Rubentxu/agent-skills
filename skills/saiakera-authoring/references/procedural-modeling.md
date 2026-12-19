# Procedural authoring with today's engine

Use this route for original characters, creatures, vehicles and environments without downloaded models. Discover schema, help and actual examples first. Prefer native recipes when advertised; otherwise compose supported instances. Current v1 baseline: Box/Sphere, local position, parent, local position trajectory; no arbitrary rotation, material or skeletal fields in Instance. Do not assume a future version has these limitations.

1. Establish physical dimensions, actor identity, silhouette, facing, anchors and shot intent. Use reversible defaults; ask only about material ambiguity.
2. Sketch a part tree, then assign unique stable IDs, positive dimensions and local offsets in meters. Parent positions accumulate; avoid cycles and double translation. Use a torso/root and child head, pelvis, limbs; distinguish logical actor from measurable piece. No invisible root unless supported.
3. Build the environment from recognizable silhouettes: station platform, rails, columns, roof, benches; boat hull/deck/cabin; creature body, jaw, eyes and repeated teeth. Approximate curves with bounded pieces only if useful at camera distance.
4. Count expanded instances before rendering; consult [budget](geometry-budget.md). Preserve original inputs and approved takes. Generate a candidate in a new path.
5. For movement consult [motion](procedural-motion.md); for evaluation consult [visual review](visual-review.md).

Recipe parameters are authoring aids, not native scene fields. The example [humanoid recipe](../recipes/humanoid.json) is a neutral design reference: translate its parts into the observed schema, never pass it directly to the CLI. Keep generator code optional, local, reviewed and bounded; do not execute arbitrary supplied code or install dependencies. Prefer native typed generators when available.

For a new asset, inspect front/side and intended camera views where supported. Reuse an approved recipe with a version and explicit parameters; avoid mutating shared definitions silently. Store recipe and scene in the user's project, not the skill installation. Do not claim whole-actor visibility from a single piece.

## Hierarchical transform route
When the schema exposes rotation, scale, pivot and actor/part identity, use them before falling back to translation-only approximations. Build pelvis, torso and limb chains with joint-local pivots; derive segment geometry from endpoints. Inspect neutral and action poses from front and side under neutral lighting. Static quaternion support does not establish animated quaternion support: inspect trajectory keys independently. Use a small blockout before detail. For additional patterns use the [character design lens](lenses/character-design.md).
