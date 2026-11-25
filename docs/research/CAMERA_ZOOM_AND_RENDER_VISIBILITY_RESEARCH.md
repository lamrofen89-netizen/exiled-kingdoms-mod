

## Follow-up audit: Hybrid actor visibility is still a single near-list, not a far-render extension (2026-11-25)

Direct inspection of `smali/net/fdgames/TiledMap/GameMapRenderer.smali`, method `updateVisibleSprites(ArrayList)`:

- Visibility refresh uses game time and interval **0.2**.
- It obtains Player X/Y.
- The candidate range is **288 world units per axis** when `ExiledKingdoms.desktop == false`; **448 per axis** when desktop is true.
- It clears the existing `VisibleSpriteBuckets` and actor list on refresh.
- It scans the supplied candidate list once and admits each sprite only if `abs(dx) < range` AND `abs(dy) < range`.
- Admitted sprites are added to the near list and bucket grid; their `visibleToPlayer` state is reset false before drawing.
- No additional far-sprite list, separate far-render distance, or second actor pass was found in this method or the inspected renderer class. This is not proof that no other system can draw actors, but it confirms Hybrid's renderer visibility update itself has no near/far extension.

### Current active archive comparison

The current renderer's previously verified candidate range is likewise **288** in its ordinary Android branch and **448** when its separate static platform/config flag is true. The meaning of that current flag is not conclusively mapped, so only the numeric behavior is compared.

### Consequence for zoom-out

Hybrid does not provide a verified built-in far-actor extension to port. Its practical lesson is instead that actor visibility remains a fixed player-relative axis-aligned near list, independent of camera zoom and terrain view bounds. A coordinated zoom-out feature would therefore need a separate actor-range policy if actors are to remain visible across the expanded viewport.

### Safety/compatibility design boundary

Do not globally increase a gameplay visibility flag or actor range without category-aware review. The renderer's supplied list can include different categories (NPCs, monsters, loot, plants, traps, effects, projectiles, etc.). A wider collector may cause objects that are intentionally excluded at distance to be rendered, or may increase CPU cost substantially. The research should first determine whether the expanded view needs only NPC/monster actors and whether those categories can be selected safely.

- **2026-11-25 follow-up:** Verified Hybrid's single near-visible collector and 288/448 per-axis ranges; no far-list extension identified in the renderer visibility method.
