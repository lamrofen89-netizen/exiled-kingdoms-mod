# WeaponFX Wand shadow cleanup — CLOSED (2026-12-05)

## Final status

**Closed by user confirmation.** The user supplied corrected male and female WFXM files and confirmed that the character shadow no longer burns/sparks. These files are the accepted reference assets. Do not continue the earlier speculative point-removal work unless a new regression is reported.

## Accepted user-provided assets

| Asset | Size | SHA-256 |
|---|---:|---|
| `male_mainhand_wand.wfxm` | 242,562 bytes | `0d39f13edf961a1711bc72054990865cdf3455939fa6f47b4784a09c0e385116` |
| `female_mainhand_wand.wfxm` | 242,562 bytes | `d1978d999d02a6cea710a259ab387bfc6bf9440a120dce7573a4a06fed3e1aae` |

Both files retain the expected WFXM v1 header and 9×11 layout. The hashes and sizes were independently calculated from the exact files uploaded by the user.

## Superseded attempts

1. `WeaponFX_Wand_ShadowCleanup_Candidate_v1.zip`: conservative Y/intensity filter. It did not resolve the visible issue.
2. `WeaponFX_FemaleWand_ManualShadowPixelRemoval_v2.zip`: manually removed 40 selected female-mask bits. User reported zero visible change.

Neither candidate is an accepted source of truth. Use the two accepted user-provided files above instead.

## Evidence boundary

- User-reported visual/runtime result: shadow is removed; issue closed.
- Assistant validation: file sizes, SHA-256 hashes, and WFXM header/layout checked.
- No Smali code was changed.
- No APK build or independent device test was performed by the assistant.
- The exact pixel-edit procedure used to create the final files was not supplied; this document does not infer or invent it.

## Related checkpoint

The Stage 24 Longbow ranged/combat path remains user-confirmed working and is independent of this Wand asset correction. Preserve it.
