# Hybrid Mod Research Journal

This file is the index for the multi-volume Hybrid-vs-active-mod research. Detailed evidence and chronological findings are preserved in the numbered volumes.

## Volumes

- [Volume 1 — Initial research, feature systems, AI, world events, dungeon generation, UI and broad architecture](HYBRID_RESEARCH_1.md)
- [Volume 2 — Combat feedback, rendering, damage processing, HitFlash, CameraShake and death attribution](HYBRID_RESEARCH_2.md)
- [Volume 3 — recovered Hybrid archives, enemy AI/quirks, Nemesis, WorldAnswer and global events](HYBRID_RESEARCH_3.md)

## Research rules

- Hybrid archives are reference material, not drop-in compatible code.
- All candidate integrations must be checked against the current active Smali archive.
- Preserve active-mod mechanics and existing hooks; prefer small hooks and new helper classes.
- Clearly distinguish confirmed Smali facts, interpretation and unverified behavior.
- No implementation or APK testing is implied by research-only findings.

## Active continuation

Volume 3 is the current working journal. It revalidates the active render/camera integration boundaries against the 2026-11-19 Smali archive and now contains the recovered Hybrid archive inventory plus the MobQuirks/MobTactics comparison. Volume 2 preserves the earlier Hybrid CombatFx and damage/death research. The active research threads carried forward are:
1. Hybrid CombatFx HitFlash and CameraShake behavior.
2. MobQuirks (39 traits), MobAbilities dependencies and selective port boundaries.
3. MobTactics tactical AI and the distinction between Hybrid's timed heal and active item-backed AI consumables.
4. Nemesis progression/adaptation and WorldAnswer elite/affix systems.
5. Blood Moon schedule, rewards and visual hooks.
6. Dungeon Trials state, progress, failure and boon progression.
7. World Events: active engine already exists; compare only event/location datasets.
8. Remaining combat feedback, damage attribution and rendering work.

## Archive provenance

Volume 1 is an exact copy of the original journal before the split. Its content SHA was verified against the former main file: `9c160504895404b50737029c4a0c8236545ef3bb`.

Volume 2's original active Smali baseline was `smali.zip`, SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`.

Volume 3 revalidates current integration boundaries against the latest active `smali.zip`, SHA-256:
`48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d` (2026-11-19 upload).

The Hybrid Smali archive was `smali_EK_Hybrid.zip`, SHA-256:
`02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`.

The numbered volumes are append-oriented research journals. Keep this index concise; add new detailed findings to the current volume rather than expanding this file.
