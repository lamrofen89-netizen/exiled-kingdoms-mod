# WeaponEnchantmentFX — Cold Start
Date: 2026-11-30
Branch: weapon-enchantment-fx
Repository: lamrofen89-netizen/exiled-kingdoms-mod

## Goal
Create an optional graphics subsystem that makes elemental weapons visually expressive without changing combat balance or replacing original weapon sprites. Prefer Java core and narrow Smali hooks.

## User-provided source archives
- `rules(20261130-104509).zip`: `rules/items.txt` includes the damage_bonus and damage_bonus_type columns. Item records provide runtime classification candidates; use actual runtime Item fields where possible, not item IDs.
- `graphics.zip`: 348 entries, approximately 41 MB. Includes texture atlases and pack files, including `graphics/items.pack`. Confirmed elemental weapon sprite names include `axe_flames`, `club_fire`, `dirk_fire`, `dirk_ice`, `dirk_shock`, `hammer_toxic`, `hatchet_fire`, `hatchet_ice`, `longbow_shock`, and `maul_toxic`. This is evidence that the game has elemental-themed weapon artwork, not proof that runtime weapon FX exist.
- `particle.zip`: 28 entries; contains actual LibGDX particle configurations and associated particle textures. Relevant configs: `fire.p`, `flame.p`, `flame_aura.p`, `ice.p`, `toxic.p`, `bonfire.p`, `torch.p`, plus `spell.p`, `simple.p`, etc. This archive is highly relevant and materially improves the feasibility of reusing existing particle assets.

## Verified archive findings
- Particle files are present and readable. `fire.p`, `flame.p`, and `flame_aura.p` are separate configs. `ice.p` and `toxic.p` are also present.
- Graphics pack names include elemental weapon sprites and elemental skill/icon names.
- `rules/items.txt` has the columns `damage_bonus` and `damage_bonus_type`; investigate them alongside runtime Item fields.
- Particle configs alone do not prove how the game loads, attaches, positions, or pools each effect. Runtime code tracing is still required.

## Code-audit leads (verify against active Smali baseline)
- Item has a damage bonus type field (reported as Damage$DamageType), plus proc-related fields.
- Existing code appears to include LibGDX particle/effect infrastructure and pooled effects.
- Candidate existing effect names previously observed: FIRE, ICE, TOXIC, FLAME_AURA, MAGIC_DAMAGE, CASTING. Their runtime suitability and asset mappings still require code verification.

## Plan
1. Inspect rendering call sites for hero equipped weapon / weapon pose and determine safe coordinates, orientation, and lifecycle.
2. Trace existing particle/effect loaders, pools, and configs to determine how effects are created, positioned, updated, and disposed.
3. Build a minimal Java core for elemental classification, FX lifecycle, settings, and debug logging.
4. Implement Fire as a reversible prototype, initially equipped weapon only; avoid changing original sprite or game logic.
5. Add attack-triggered intensity and hit effects only after weapon-follow placement is reliable.
6. Extend to Cold, Shock, Toxic, then additional types supported by verified runtime data.
7. Add optional quality settings and OFF toggle; measure performance and test devices.

## Initial candidate assets (not yet runtime-tested)
- Fire: `particle/fire.p`, `particle/flame.p`, `particle/flame_aura.p`
- Cold: `particle/ice.p`
- Toxic: `particle/toxic.p`
- Other supporting: `particle/bonfire.p`, `particle/torch.p`, `particle/spell.p`

## Current status
Branch created from `main`: `weapon-enchantment-fx`.
Research archives were inspected. No implementation patch has been made yet.
