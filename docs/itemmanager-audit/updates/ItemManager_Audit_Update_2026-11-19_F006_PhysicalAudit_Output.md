# F-006 — PhysicalAudit output format recheck (2026-11-19)

## Baseline and method

- Current Smali: `smali.zip`
- SHA-256: `48c0b7a3659da8efa99ed3059dc0b418d511e8769c5cbc503f2a04b0d40e740d`
- `mod/ItemManagerPhysicalAudit.smali` SHA-256: `9e64e835b0386e0f8787955936be3e7d68e5ccfb62ed5e9ede400f3ff55f5f24`
- `mod/ItemManagerTraceDiagnostic.smali` and `mod/ItemStatusDebugLog.smali` were inspected alongside the audit class.
- Python archive inspection only. No source edits, APK build or runtime test.

## Confirmed findings

1. `auditBag(Items)` and `auditEquipment(CharacterInventory, CharacterSheet)` emit section BEGIN/END markers.
2. Each physical slot is also passed to `ItemManagerTraceDiagnostic.logSlot(...)`. That line contains owner type/id (when a canonical OwnerToken is available), owner identity, object identity/class, slot, caller/physical item IDs, units and any existing record's itemId/InstanceId. The trace line explicitly appends a newline.
3. The separate `ItemManagerPhysicalAudit.auditSlot(...)` constructs a `PHYSICAL_AUDIT slot=... itemId=...` row, but it does not append owner type/id to that row.
4. `auditSlot()` sends the row through `ItemStatusDebugLog.logText()`. `logText()` delegates directly to `write()`, and `write()` writes the supplied string verbatim. It does not add a newline.
5. Therefore consecutive `PHYSICAL_AUDIT` rows are concatenated unless another emitted log entry happens to separate them. The adjacent `IM_SLOT` records provide owner/slot context, but they do not repair the malformed physical-audit row boundaries.

## Status

- **CONFIRMED / STATIC:** the old F-006 line-concatenation defect remains in the current source.
- **PARTIALLY MITIGATED:** owner identity is now available in the preceding `IM_SLOT` trace record for each slot, so the audit session can often be correlated by slot and ordering. The `PHYSICAL_AUDIT` row itself still has no owner header.
- **NOT RUNTIME-VERIFIED:** no new log from an APK built from the 2026-11-19 source was inspected.

## Narrow correction candidate (not implemented)

- Append a newline to the string built by `auditSlot()` before calling `ItemStatusDebugLog.logText()`. Do not globally change `logText()` or `write()`, because many other diagnostics construct their own delimiters and a global newline could alter unrelated log formats.
- If self-contained rows are desired, add the resolved owner type/id to the physical-audit row through a small helper rather than broadening the existing method's register footprint.
- After correction, validate that every non-empty bag/equipment slot produces one complete physical-audit line and that owner, slot and physical itemId align with the corresponding `IM_SLOT` trace line.

No patch is prepared. F-006 remains open until the targeted formatting correction is built and a resulting log is inspected.
