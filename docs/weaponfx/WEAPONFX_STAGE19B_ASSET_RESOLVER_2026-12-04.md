# WeaponFX Stage 19B — side-effect-free asset resolver (2026-12-04)

## Baseline
- User-uploaded `EK ENB 3.0_src.zip`
- SHA-256: `4a5861c51588dd225eb53fadf81581f04788d9b9350d5467cf4a6f02851a370c`
- 5,052 ZIP entries, 4,825 Smali files; ZIP CRC passed.

## Added helper
`smali/net/fdgames/mod/weaponfx/runtime/WeaponFXAssetResolver.smali`

Public contract:
`resolve(Lnet/fdgames/GameEntities/Character;I)Ljava/lang/String;`

The method returns the exact loaded composite AnimationSet key for the current spriteIndex slot, or null if no exact match is proven.

## Lookup path
1. Require a Player and valid spriteIndex slot.
2. Require CharacterSheet and its inventory.
3. Read gender using Character.j0().
4. Try CharacterSheet.A() mainhand identifier.
5. Build `composite/<gender>_<mainhand-id>`.
6. Read the integer AnimationSet index stored in the requested spriteIndex slot.
7. Read that AnimationSet from AnimationLoader.a and compare AnimationSet.name to the candidate key.
8. If mainhand does not match, repeat with CharacterSheet.F() offhand identifier.

## Important safety property
The resolver does not call GameAssets.b(). That method can lazily instantiate an AnimationSet and return -1 on its first creation path. The new helper is read-only and relies on the existing Player.W() asset setup.

## Static validation
- Every referenced field and method signature was found in the exact baseline.
- Branch labels resolve.
- Register references v0-v6 fit .locals 8.
- No GameAssets.b() call or AnimationSet construction.
- Candidate ZIP contains only the new resolver and README; CRC passed.

## Scope limits
- Resolver is not yet integrated into WeaponFXLayerProbe.
- FrameMapper is a separate Stage19A candidate.
- No generic WFXM cache or renderer is included.
- No Smali assembly, APK build, install, launch, or device test was performed.

## Candidate artifact
`WeaponFX_AssetResolver_Candidate_2026-12-04.zip`
SHA-256: `497c92f39d0dc0cf834bf0149c7d0d6d0a6baa4722af60d9035242b10df39de0`
