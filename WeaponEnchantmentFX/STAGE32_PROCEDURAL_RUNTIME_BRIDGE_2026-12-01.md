# Stage32 — Procedural Fire Runtime Bridge
Date: 2026-12-01
Branch: weapon-enchantment-fx

## Goal
Route classified Fire weapons from existing runtime Smali hook to Stage31 generated RGBA frame. Active Fire sprite path is bypassed after classification.

## Patch
- New Java `ProceduralFireRuntime.java`: Pixmap RGBA8888, generated frame, cached Texture, update every >=40ms, Batch.draw(Texture), packed Batch color restored in finally.
- Stage31 `ProceduralFireCore.java` included unchanged.
- Modified `WeaponEnchantmentFXSmaliRuntime.smali`: after Fire classification, call bridge with Batch, actor scale, actor X/Y anchor, then return.
- Master/Fire gates and Fire classification retained.

## API verification against uploaded baseline
Confirmed exact Smali signatures for Pixmap constructor/drawPixel, Texture constructor/draw(Pixmap), Batch packed color/setColor/draw(Texture,float,float,float,float).

## Checks
- Stage31 Java core compile and smoke test PASS.
- Smali static checks PASS: bridge call, low v0-v3 registers, gates/classification preserved, unique labels.

## Not verified
Java bridge compilation with GDX classpath, D8, Smali assembly, APK build/install/in-game. Runtime anchor remains actor-relative. Texture upload performance and visible result unknown.

## Patch archive
`WeaponEnchantmentFX_Stage32_ProceduralRuntimeBridge_v0.1.zip`
SHA-256: `ecdf03a2b11549b90544a4cb9d23fff51f1ad7f60353ffd9821bc14fa6cd06be`

Next: compile/merge Java bridge, assemble/build, then test generated flame on Fire weapon with master/toggle and idle/movement/facings. Do not resume sprite geometry tuning.
