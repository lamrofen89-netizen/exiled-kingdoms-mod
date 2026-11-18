# Hybrid Mod Research Journal

This file is the index for the multi-volume Hybrid-vs-active-mod research. Detailed evidence and chronological findings are preserved in the numbered volumes.

## Volumes

- [Volume 1 — Initial research, feature systems, AI, world events, dungeon generation, UI and broad architecture](HYBRID_RESEARCH_1.md)
- [Volume 2 — Combat feedback, rendering, damage processing, HitFlash, CameraShake and death attribution](HYBRID_RESEARCH_2.md)

## Research rules

- Hybrid archives are reference material, not drop-in compatible code.
- All candidate integrations must be checked against the current active Smali archive.
- Preserve active-mod mechanics and existing hooks; prefer small hooks and new helper classes.
- Clearly distinguish confirmed Smali facts, interpretation and unverified behavior.
- No implementation or APK testing is implied by research-only findings.

## Active continuation

Volume 2 is the current working journal. Its latest research scope is the combat visual-feedback pipeline:
1. Hybrid CombatFx HitFlash and CameraShake behavior.
2. Active Character rendering and Batch state composition.
3. Active HIT dispatch and aggregate missingHP delta.
4. NPC death lifecycle and killer/source classification.
5. Projectile, trap, MapEffect and ScriptedAction damage routes.
6. Remaining periodic/status-effect and scripted damage producers.

## Archive provenance

Volume 1 is an exact copy of the original journal before the split. Its content SHA was verified against the former main file: `9c160504895404b50737029c4a0c8236545ef3bb`.

The active Smali archive used for the combat audit was `smali.zip`, SHA-256:
`229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`.

The Hybrid Smali archive was `smali_EK_Hybrid.zip`, SHA-256:
`02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`.

The numbered volumes are append-oriented research journals. Keep this index concise; add new detailed findings to the current volume rather than expanding this file.
