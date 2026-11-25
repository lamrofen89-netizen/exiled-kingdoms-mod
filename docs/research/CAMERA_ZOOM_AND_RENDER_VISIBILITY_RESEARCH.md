

## Follow-up audit: actor draw implementations and sprite scale variability (2026-11-25)

Current Smali class scan found MapSprite-family classes with direct Batch draw implementations:

- Character
- StaticNPC
- Loot
- MapEffectEntity
- MapItem
- PlantSpawn
- Projectile
- Trap

Dynamic NPCs inherit the Character draw implementation, so the likely far-monster candidate path uses Character rendering, not a dedicated monster renderer.

Character's draw method is stateful/complex compared with StaticNPC:
- it contains floor/level-aware shadow handling;
- accesses renderer/global color state and changes Batch color;
- performs additional visual state logic beyond drawing the base texture.

StaticNPC's draw is simpler: lazily resolves sprite index/region and draws its region at the actor's world coordinates.

Character sprite sizing is not globally fixed to 1.0: constructors accept a rules-provided `size` parameter and copy it into `drawsize`; one constructor path can multiply drawsize by 1.5. Actual visible footprint therefore varies by actor/rules and further weakens a single geometric “safe distance” assumption based only on camera viewport.

For far rendering, candidate scope should remain category-filtered dynamic NPCs (possibly hostility-filtered after validating faction semantics), rather than drawing every MapSprite family outside the native range. Other categories have distinct gameplay/visual behavior and are not part of the current “distant monsters” requirement.

No implementation or runtime testing has been performed.
