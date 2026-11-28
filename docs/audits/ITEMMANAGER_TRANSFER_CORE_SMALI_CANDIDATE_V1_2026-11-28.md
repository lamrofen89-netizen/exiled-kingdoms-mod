# ItemManager Transfer Core Smali Candidate v1 — 2026-11-28

## Source baseline

Exact uploaded archive: `EK ENB 3.0_src(7).zip`
SHA-256: `709ad2ebb722535ce730e5b0104181ea1d8b4003f6b5eb65455dc807f78d0d12`

Baseline was reopened and exact fields/methods verified before candidate creation.

## Candidate

`ItemManagerTransferCore_Smali_JavaMigrationCandidate_v1_20261128.zip`
SHA-256: `7dcc71251189be704c5657b4e8e899e386f7eb9f1264eefefea75f4740c8053b`

Changed-only archive entries:
- `smali/net/fdgames/mod/ItemManagerTransferCore.smali` (new)
- `smali/net/fdgames/mod/ItemStatusManager.smali` (only `transferSlotIfMatches` replaced)
- `README.md`

## Migration design

The validated Java prototype semantics were translated directly into Smali text; no Java-to-DEX step is used.

- Existing `public static synchronized transferSlotIfMatches(Object,int,int,Object,int):boolean` facade remains synchronized; lock/monitor boundary unchanged.
- Owner resolution remains in facade.
- Core receives the canonical `owners:WeakHashMap`, resolved owner tokens, source/destination slots and expected itemId.
- Existing `ItemManagerPhysicalResolver.getPhysicalItemId(Object,int):int` is unchanged and invoked from Core only after source validations, and only for a destination record conflict whose itemId differs from the expected item. This preserves the original conditional resolver call order.
- Mutation moves the exact same `ItemRecord` reference. No cloning, InstanceId generation, or status copy.
- Facade retains diagnostic begin/end, before/after slot logs and failure-category messages. Record snapshots are references captured only for diagnostic output.
- Success/failure categories and source preservation semantics are retained.

## Exact descriptor checks

Verified against the baseline:
- `ItemStatusManager.owners:Ljava/util/WeakHashMap;` (static final)
- `ItemStatusManager$ItemRecord.itemId:I` (public final)
- `ItemManagerPhysicalResolver.getPhysicalItemId(Ljava/lang/Object;I)I`
- Existing synchronized facade descriptor.

Candidate's Core descriptor and facade invoke-range were cross-checked.

## Validation

- Baseline SHA verified.
- ZIP CRC PASS.
- Exactly 3 entries; no duplicates.
- Changed/new class labels: duplicate-label scan PASS.
- Branch target scan PASS.
- Local register bounds scan PASS.
- Core/facade method descriptor and invoke register range checks PASS.
- Independent Python semantic comparison of original behavior vs Core model: 20,000 randomized cases PASS. Compared boolean outcome, owner-map state, item identity metadata/status preservation and exact-record reference movement on success.
- Structural overlay check: only the new Core class and the selected facade method differ.

## Not performed / gate

No Smali assembler or Apktool assembly was available in this environment. No APK build/install/runtime test performed. Treat as a static candidate, not a tested APK.

User build gate: apply to exact baseline, assemble with Apktool M, then focused tests:
1. normal transfer success, same InstanceId/status/Forge data;
2. source owner/map/record missing and itemId mismatch failures;
3. destination record already tracking expected item failure;
4. conflicting stale destination record, physical proof positive replacement;
5. conflicting destination record, physical proof negative failure;
6. failure must preserve source record;
7. same-owner transfer and separate owner transfer sanity;
8. save/load and transfer callers regression spot checks.

Do not expand migration to other transaction primitives before this gate is accepted.


## Build failure correction

User-reported Apktool M build failed with `Invalid register: v16`. Root cause: `.locals 12` caused p4 to map to v16. Candidate v1 is superseded and must not be used. See the v2 correction audit.
