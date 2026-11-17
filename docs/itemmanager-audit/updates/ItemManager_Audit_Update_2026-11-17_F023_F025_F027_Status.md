# ItemManager audit status update — F-023, F-025 and F-027

## F-023 — MapContainer coordinate uniqueness

### Checked resource set

- Archive: `tmx(4).zip`
- SHA-256: `534ddffec67c652e27c9d156e3fcdd0442c6533ecff0d877409e17522d421bd8`
- 173 TMX files.
- 651 MapContainer objects across 113 maps.
- Exact-coordinate and integer-normalized-coordinate duplicate checks both returned zero duplicates.

### Disposition

**CLOSED for the checked archive.** The owner-key coordinate collision was not found in the supplied map set. This closure is scoped to the exact archive hash above; it is not a statement about future map additions or a different resource build. Do not request the same TMX archive again for this census.

## F-025 — user-directed cancellation

F-025 is marked **CANCELLED BY USER**. No further static analysis, runtime test, patch, or roadmap action should be scheduled under this ID unless the user explicitly reopens it. Historical notes remain preserved as history only.

## F-027 — unresolved historical identifier

### Accessible source checks

- `ItemManager_Full_Technical_Audit_CONTINUATION_v1_31.md`: no occurrence of `F-027`.
- `ItemManager_Full_Technical_Audit_CONTINUATION_v1_32.md`: no occurrence of `F-027`.
- `ItemManager_Full_Technical_Audit_CONTINUATION_v1_0.md`: no occurrence of `F-027`.
- `ItemManager_Audit_CONTINUATION_v1_42_ANNOTATED.md`: contains only a status-table row `F-027 | Open, Medium/conditional | Без изменения`; no finding description or evidence is attached to that ID.
- The v1.47 register and handoff also state that the definition was not found.
- The historical handoff reports missing continuation sections v1.18–v1.41. Those missing documents are not present in the accessible Library search results for this pass.

### Disposition

**UNRESOLVED — do not assign a meaning to F-027.** The v1.42 status row proves that the ID was in use by that point, but does not establish what it describes. The definition may be in the missing continuation history. Do not reuse the ID for a new finding and do not invent a description.

## Verification boundary

No Smali was changed. No APK was built. No runtime test was performed in this status update.
