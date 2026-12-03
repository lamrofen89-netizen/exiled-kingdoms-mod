# Cold Start — Exiled Kingdoms Mod — 2026-12-03

## Current focus: WeaponEnchantmentFX

Work is continuing on the procedural weapon-enchantment rendering pipeline. The goal is to render elemental effects from weapon geometry/masks rather than relying on crude full-sprite overlays.

### Confirmed work and findings on 2026-12-03

- Continued inventory and analysis of weapon/projectile/effect sprites and mask data.
- The current ranged-weapon task includes shortbows and the fire bow.
- **Fire bow uses projectile sprite `arrow3`**. Any fire-arrow rendering path must account for this sprite explicitly; do not assume the standard arrow sprite.
- Stage 16 audited the ranged/longbow path.
- Stage 17 investigated a joint melee/ranged rendering issue and captured diagnostics for sword + shortbow.
- Stage 17.1–17.4 produced register-safe diagnostic candidates and joint-capture work.
- Stage 18A generated shortbow mask candidates.
- Stage 18B produced a shortbow fire-renderer candidate.
- User supplied gameplay video `786326.mp4` and `WeaponEnchantmentFX_log.txt` on 2026-12-03 for visual/runtime diagnosis. The video/log must be reviewed before claiming the latest renderer is correct. Do not treat the candidate patches as verified release builds.

### Immediate next steps

1. Review the supplied 2026-12-03 gameplay capture and matching WeaponEnchantmentFX log.
2. Verify the shortbow/fire-bow geometry and mask mapping in the current source baseline.
3. Add explicit `arrow3` handling for the fire bow's projectile visuals.
4. Keep flame constrained to weapon/projectile geometry; avoid a rectangular or whole-sprite glow.
5. Compare the next capture against the previous diagnostic stages and fix the actual mismatch rather than adding broad overlays.
6. Keep diagnostic logging controllable and avoid excessive per-frame logging.

## Project engineering rules

- Treat the current user-supplied source archive as authoritative. Verify the exact baseline and SHA-256 before any Smali edits.
- Use Python for Smali inspection, transformations, and validation.
- Prefer new helper classes and narrow hooks over invasive edits to original game classes.
- Never invent class or method signatures; inspect the source first.
- Preserve existing game logic and minimize injected changes.
- Check register limits and invoke/move-result rules before delivering Smali.
- Patch ZIPs must contain only files that need replacement, not the entire project.
- Do not claim an APK was built, installed, or tested unless that actually happened.
- Document meaningful changes and test results in this repository.
- Keep this cold-start document current so work can resume after losing the conversation.

## Current known project state

- WeaponEnchantmentFX remains under active development; Stage 18B is a candidate, not a confirmed final implementation.
- Fire bow projectile sprite `arrow3` is a required special case.
- Earlier rendering investigations included per-cell alpha/mask atlases, UV destination transforms, geometric segment profiles, and projectile/effect inventories.
- The project also contains ongoing Forge and ItemManager Java/Smali migration work. Do not disturb those subsystems while changing WeaponEnchantmentFX unless a verified dependency requires it.

## Recovery checklist for a new conversation

1. Read this file and `docs/PROJECT_STATUS.md`.
2. Read `WeaponEnchantmentFX/STAGE30_COLD_START.md` for the older renderer history, treating this 2026-12-03 document as the newer status for current shortbow/fire-bow work.
3. Inspect the latest source archive and calculate its SHA-256 before editing.
4. Ask for/retrieve the current Smali baseline if it is not attached to the active conversation.
5. Inspect the latest Stage 18B candidate and its predecessor before making changes.
6. Reproduce the issue from the user's latest capture/log; distinguish observed behavior from hypotheses.

---
Updated: 2026-12-03
