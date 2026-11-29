# VerifyError correction — Diagnostic Coverage patch — 2026-11-29

## User-reported crash

The first diagnostic patch failed Android verification during class loading:

`VerifyError` in ItemStatusManager.moveAdapterSlotRecord and swapAdapterSlotRecords: register v2 was a generic Object from HashMap.get but the diagnostic helper descriptor required ItemRecord.

## Root cause

HashMap.get is erased and returns Object. The diagnostic facade passed v2 directly to logRecordSnapshot(..., ItemRecord) without a check-cast. The verifier correctly rejected the typed invocation.

## Corrected artifact

`IMJ4_SwapSlot_MoveSlot_DiagnosticCoverage_v1_VerifierFix.zip`

SHA-256: `379204e3d9597d31a196516d3ff1847563d8bc411128d38688f423ebe23db33a`

Fix: add explicit `check-cast v2, ItemStatusManager$ItemRecord` after each `move-result-object v2` in both diagnostic facades. Eight cast insertions total: four in MoveSlot, four in SwapSlot.

Validation:
- ZIP CRC: PASS
- Both facade methods: each of 4 v2 object results has a matching explicit cast
- Patch scope: one Smali file + README
- Mutation cores unchanged
- Static check only; Apktool assembly/APK build/runtime not performed

The previous diagnostic archive is invalid and must not be installed. Use the VerifierFix archive instead.
