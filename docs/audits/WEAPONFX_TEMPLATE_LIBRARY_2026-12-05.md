# WeaponFX template library audit and reduction
Date: 2026-12-05

## Result

The 161-entry WFXM batch can be reduced losslessly to **49 canonical WFXM assets plus 161 SpriteKey aliases**.

This result was independently checked against the supplied archives, not inferred from filenames:

- The source geometry report `output/generation_report.json` contains 49 generated geometry families.
- Those families account for exactly 161 members.
- All 161 WFXM member files exist in the supplied batch.
- For every family, every member's complete WFXM byte payload is identical to the representative payload (SHA-256 equality / byte-for-byte comparison).
- Thus each family can resolve to one canonical WFXM file without changing any mask bit.
- The reduced set contains 10,724,238 raw WFXM bytes versus 34,794,382 bytes in the original 161-file set: **69.18% less raw asset data**.
- Original batch manifest: 161/161 PASS, zero review, zero errors. This is structural validation, not a 161-weapon in-game visual sign-off.

## Deliverable

Local patch archive: `WeaponFX_TemplateLibrary_49_Patch_2026-12-05.zip`

- 49 canonical WFXM files
- `registry/weaponfx_templates.json`: 161 SpriteKey aliases mapped to 49 template IDs
- `tests/validate_templates.py`: offline registry/file/hash checks
- `README.md`: scope and integration caveats

Archive SHA-256: `4c937c444dcbc34c62af72b21ca581fb4bacbcb85dae90264d04880bb6e29a10`

ZIP CRC: PASS. Archive entries: 52. Canonical WFXM count: 49.

## Validation performed

1. Geometry family count: 49.
2. Sum of family members: 161.
3. Alias coverage: 161/161.
4. Missing member WFXM payloads: 0.
5. Within-family byte mismatches: 0.
6. Canonical template files present: 49/49.
7. Canonical file SHA-256 checks: PASS.
8. Alias target integrity: PASS.
9. Family member count vs alias count: PASS.
10. ZIP CRC: PASS.

The reproducible test script reports:
- PASS: 49 canonical assets
- PASS: 161 aliases
- PASS: all template IDs resolve
- PASS: all files exist and SHA-256 matches
- PASS: family member counts match alias registry

## Important distinctions

- 49 is the minimum under the source generator's existing exact geometry-family grouping and the byte-identical WFXM test. No approximate silhouette merging, mirroring or geometric transforms were used.
- The family report itself defines compatible frame-grid groupings. Mainhand, offhand, male/female and ranged/normal variants remain separate wherever the report assigns separate families.
- WFXM payload identity is stronger than visual similarity: every alias in a family uses exactly the same bytes.
- The 161-entry source archive remains the reference and must not be deleted.

## Known unresolved issue: Wand shadow

The male and female Wand masks remain separate templates (GEO-052 and GEO-022). The reported shadow illumination issue is not fixed by this reduction. The source alpha/segmentation must be corrected and both Wand masks regenerated and visually revalidated. Do not globally raise alpha threshold.

## Runtime integration status

**Not yet integrated into the game runtime.** The current Generic Renderer constructs the WFXM path directly from the resolved `composite/<SpriteKey>` path. A runtime alias resolver still needs a narrow hook, with exact current Smali signatures and register validation. The reduced archive is a tested data-layer candidate, not an installed game patch.

Preserve the accepted Zweihander and Shortbow renderer/cache paths. They must not be redirected through the new alias resolver without a separate regression plan. Battleaxe's existing special-case canonicalization must also remain intact.

No APK build, install or in-game test was performed for this data package.
