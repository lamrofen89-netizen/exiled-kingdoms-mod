# WeaponFX Stage 23 — first generic mainhand integration candidate (2026-12-04)

## Scope

Combined the generic helper chain and a narrow first-use Probe branch for male mainhand Battleaxe.

- Archive: `WeaponFX_Generic_Mainhand_Battleaxe_Stage23_Candidate_2026-12-04.zip`
- SHA-256: `8ba36004233ba154b927b70564cb8e1e9ca1056df3523b6935230c026e91df13`
- Base: user-uploaded `EK ENB 3.0_src.zip`
- Base SHA-256: `4a5861c51588dd225eb53fadf81581f04788d9b9350d5467cf4a6f02851a370c`

## Patch contents

New Smali:
- `WeaponFXAssetResolver.smali`
- `WeaponFXFrameMapper.smali`
- `WeaponFXGenericMaskCache.smali` (Stage20A R2)
- `WeaponFXMaskTransform.smali` (Stage21)
- `WeaponFXGenericLayerRenderer.smali` (Stage22)

Modified:
- `WeaponFXLayerProbe.smali`

Asset:
- `assets/weaponfx/male_mainhand_battleaxe.wfxm` (9×11 A56)

## Dispatch constraints

The new branch requires:
- `CharacterSheet.A() == "mainhand_battleaxe"`
- character gender key `male`
- resolver result exactly `composite/male_mainhand_battleaxe` for the current spriteIndex slot.

This exact key check prevents the generic branch from activating for offhand, even if the resolver can resolve offhand keys. No other weapon family is enabled.

## Preserved paths

- Shortbow branch and renderer unchanged.
- Zweihander branch and renderer unchanged.
- Existing `WeaponFXLayerRenderer` unchanged.
- Combat/movement switching untouched.
- No generic offhand dispatch.

## Static validation

- Probe branch labels resolve; no duplicate labels; max local v14 within `.locals 15`.
- Generic renderer labels resolve; no duplicate labels; max local v15 within `.locals 16`.
- Helper call descriptors and `weaponfx/<basename>.wfxm` internal asset path checked.
- ZIP CRC passed; only the six relevant Smali files, one Battleaxe WFXM asset and README are included.

## Not performed

- No Smali assembler execution.
- No DEX/APK build, install or launch.
- No device/runtime test.
- Treat as an integration candidate, not a confirmed working patch.

## User test plan

1. Build/install against the matching decoded APK baseline.
2. Launch to main menu to catch early class-load failures.
3. Equip male mainhand Battleaxe and observe idle and attack frames.
4. Check all atlas frames and flip states; no particles outside the axe.
5. Confirm Shortbow and Zweihander are unchanged.
6. Confirm other weapons/offhand do not activate the new branch.
7. Save/load and location-transition smoke test.

If the build fails, preserve the exact Apktool error and source line. Do not patch blindly from a generic register error.
