# ForgeUpgradeData Java Port v3 — Production Clean checkpoint (2026-11-27)

## Accepted status

**Closed and stable.** The user installed the Production Clean patch after the Probe v2 runtime test and confirmed that everything works.

## Architecture

- `ForgeUpgradeData.smali`: stable public facade preserving existing caller signatures.
- `ForgeUpgradeState.smali`: Java Core state/validation/read-write logic.
- `ForgeUpgradeState$ItemStatusAccess.smali`: adapter interface.
- `ForgeItemStatusAdapter.smali`: bridge to ItemStatusManager.
- Existing Core classes are already in the supplied source; the production patch only replaces the facade and adapter to remove temporary probe instrumentation.

## Probe investigation and cleanup

- Runtime Probe v1 produced excessive per-call logging in hot `getLevel()` and ItemStatusManager read paths. User reported Grimoire lag.
- Probe v2 limited sampling and removed hot-path logging. User confirmed the lag disappeared.
- Probe v2 was then used to confirm the Java path in actual gameplay; its temporary diagnostic output is not part of Production Clean.
- Production Clean retains no `FORGE_JAVA_PROBE` markers in the four Forge Java port files inspected in the current source.

## Runtime evidence — user log `forge_debag_3.txt`

- ItemId 7305, InstanceId 117: level 0 → 1.
- ItemId 3004, InstanceId 204: level 2 → 3 → 4 → 5 → 6.
- At level 6, another upgrade attempt did not change the value. Max level enforcement confirmed.
- Each successful write was followed by a status readback showing the new level.
- Only three initial `getLevel` sample markers appeared; no high-volume probe stream.
- User confirmed the Production Clean patch subsequently works in-game and that Grimoire lag is gone.

## Source baseline

User supplied `EK ENB 3.0_src.zip` on 2026-11-27:

- Size: 5,707,203 bytes
- ZIP entries: 5,001
- Smali files: 4,778
- ZIP CRC: passed
- SHA-256: `7d75ea397fcf3d5a05855361f559d3ee398b056e29569e02b29fb531455bb4ab`

Exact production payload comparison:

- `smali/net/fdgames/mod/ForgeUpgradeData.smali`: exact match.
- `smali_classes2/net/fdgames/mod/forge/ForgeItemStatusAdapter.smali`: exact match.
- `ForgeUpgradeState.smali` and `ForgeUpgradeState$ItemStatusAccess.smali` are present in the baseline and contain no Probe markers.

## Patch artifact

- `ForgeUpgradeData_JavaPort_v3_PRODUCTION_CLEAN.zip`
- Contains only the replacement facade, replacement adapter, and README.
- ZIP integrity/static payload check passed.
- ZIP SHA-256: `b5a64a180734ba806cb41f9c477e4cbd138a2a0547863b7be5b20f7f9fb1050b`.

## Validation boundaries

- Static inspection/archive validation: performed.
- Apktool build by maintainer: **not performed**.
- Runtime build/install/test: performed by user; **confirmed working**.
- Accepted result: stable production Java port, Probe removed, no Grimoire lag.

## Next Forge task

Continue with the next approved roadmap task: audit integration of elemental damage and resistances with Forge upgrades. Do not reopen the accepted ForgeUpgradeData core unless a regression is reported.
