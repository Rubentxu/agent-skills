# Anatomy and pose-first authoring

For humanoid action, define pelvis, waist, spine, neck, head, shoulders, elbows, wrists, hips, knees, ankles and feet as landmarks in meters. Preserve proportions and stable identity. Design key poses before interpolating: neutral, anticipation, extreme, reaction, recovery or final state. Inspect front and side silhouettes and intended camera. Check attachment, joint range, support and ground penetration; do not infer physical stability solely from a silhouette.

Use native articulated transforms if discovered. For translation-only engines compute landmark positions with trigonometry and approximate inclined limbs with overlapping bounded pieces. Convert world landmarks to parent-local offsets once; avoid double root motion. Check segment length and gaps across intermediate frames, not only endpoints. This is a rigid proxy, not skeletal deformation or a physics simulation. Keep a small reusable parameterized pose recipe in the project; do not claim unsupported fields.

For a fall, distinguish loss of support, descent, contact and settling. Preserve the requested final pose. Use approximate center of mass/support checks only when assumptions are stated; visual review remains necessary.
