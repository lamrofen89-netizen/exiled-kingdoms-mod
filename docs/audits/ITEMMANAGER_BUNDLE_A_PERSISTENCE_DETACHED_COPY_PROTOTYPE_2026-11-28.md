# ItemManager Bundle A — Persistence detached-copy prototype (2026-11-28)

## Exact baseline
- Archive: `EK ENB 3.0_src(5).zip`
- SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
- Bundle A source: `smali/net/fdgames/mod/ItemManagerPersistence.smali`

## Confirmed defect
`capture()` copied the canonical record's `statuses` HashMap reference directly into `RecordData.statuses`. The persistence DTO therefore retained a live mutable map.

`restore()` used `putAll()`, which detached the map container but copied references to mutable `ItemStatus` objects. Thus capture and restore both had aliasing paths.

## Scratch correction
A non-installable one-file prototype was created:
- `ItemManagerPersistence_deepcopy_scratch_v2.zip`
- Changes only `ItemManagerPersistence.smali`
- Added `copyStatuses(HashMap)`: returns null for null input; otherwise creates a new map and copies each non-null `ItemStatus` into a new instance using the verified no-arg constructor, then copies `value` and `expiresAt` fields. Null values are preserved.
- `capture()` uses the helper before assigning DTO status map.
- `restore()` uses the helper before populating the freshly created canonical record's status map.

## Static checks performed
- Branch targets: 14 checked, no missing labels.
- Labels: no duplicates detected.
- Method headers: no duplicates.
- Explicit v-register scan: no out-of-range local registers found.
- Constructor/fields verified in baseline: `ItemStatusManager$ItemStatus.<init>()`, `value:J`, `expiresAt:J`.
- Apktool is not available in this environment; no assemble/build/runtime claim.

## Important limitations
This is a focused aliasing correction prototype only. It does **not** solve Persistence's P-lock -> Manager/Registry/Seed/Diagnostic lock inversion, live traversal of canonical maps, physical sampling while locked, or detached structural snapshot design. It is not an installable patch and has not been integrated into Bundle A.

## Next
Continue the lock/snapshot architecture. Treat this prototype as evidence for the specific DTO aliasing defect, not as a release candidate.
