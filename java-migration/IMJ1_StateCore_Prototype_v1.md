# IM-J1 ItemManager Java State Core Prototype v1

Date: 2026-11-27
Status: Isolated prototype; not production integration.

## Base
Current Smali archive SHA-256: `7d75ea397fcf3d5a05855361f559d3ee398b056e29569e02b29fb531455bb4ab`.

## Source
- `java-migration/src/net/fdgames/mod/itemmanager/ItemManagerStateCore.java`
- `java-migration/test/net/fdgames/mod/itemmanager/ItemManagerStateCoreTest.java`

## Scope
Pure Java state model: weak owner keys, identity lookup/create with explicit eligibility, itemId mismatch behavior, status CRUD and expiry, slot/owner clearing, move, swap, transfer, reset.

## Validation
- `javac -source 8 -target 8`: PASS
- Test: PASS, 30 checks
- ZIP integrity: PASS
- D8/classes4.dex: not produced
- Smali integration: not performed
- APK build/install/runtime: not performed

## Important compatibility correction
- `itemId <= 0`: returns null without clearing an existing record.
- Positive identity-ineligible item: clears the slot record even when the call is read-only.
- Existing status value remains readable after expiry; active check uses `expiresAt == 0 || now < expiresAt`.

Do not install this prototype as a production replacement. Next work: extend test coverage for exact transfer semantics and design the DTO/facade compatibility boundary.
