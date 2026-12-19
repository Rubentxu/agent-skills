# Procedural motion

Use observed world-clock trajectory keys and interpolation. Root translation moves descendants; child keys are local to their parent. Define a small set of synchronized poses and repeat only within the shot's required world interval. For current translation-only instances approximate limb swing with local offsets; do not call this rotation, skeletal animation or natural gait. Check limb attachment, ground contact, silhouette and screen direction visually at key phases and cuts. Avoid double-applying root displacement.

Use native rotation, articulation, clips or time mapping only when the installed contract advertises them. Preserve montage/world clock distinction; replay is not slow motion. If unsupported, state the limitation and propose a reversible approximation rather than inventing fields.

For complex humanoid action use [anatomy and poses](anatomy-and-poses.md) before animating. For causal beats use [cinematic choreography](cinematic-choreography.md).
