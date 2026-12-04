# WeaponFX Stage 20A-R1 — generic mask cache correction (2026-12-04)

## Finding
Reviewing the Stage20A candidate source revealed that `getOpaquePoints()` stored the WFXM byte array in v6, then reused v6 for the point-cache lookup result. On a cache miss, the decode loops attempted `aget-byte` from the now-null v6.

## Correction
The revised helper preserves the loaded WFXM byte array in v5 and uses v6 exclusively for the point-cache lookup/result. Both the count and fill loops now read the packed bytes from v5. Cache key semantics and MSB-first bit decoding are unchanged.

## Candidate
- `WeaponFX_GenericMaskCache_Stage20A_R1_Correction_2026-12-04.zip`
- SHA-256: `141a2bdaefe57d6304a9b9fb6763c2824c8c2c766cfe593958dadcd31505f533`
- Contains only the corrected `WeaponFXGenericMaskCache.smali` and README.

## Validation and limits
- Register lifetime reviewed in the complete method.
- No assembler available; Smali syntax is not assembler-verified.
- No APK build, installation, launch, or device test.
- This remains a helper candidate and must not be installed alone.
- Previous Stage20A candidate is superseded.

## Next
Build the generic renderer using the exact resolver and mapper contracts. Apply UV flips to a copied point array so shared cached mask points remain immutable. Preserve signed destination rectangle dimensions. Do not update DynamicLight until its centroid uses the identical coordinate transform.
