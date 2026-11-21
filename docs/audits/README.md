# Audit index

Current audits and historical records for the Exiled Kingdoms Android/Smali project.

## Current

- [ItemManager physical consistency and HeroEquipmentItemBridge VerifyError — 2026-11-21](ITEMMANAGER_PHYSICAL_CONSISTENCY_VERIFYERROR_2026-11-21.md) — one-file correction user-tested; inactive companion owner records remain an open persistence question.
- [Independent ItemManager restart validation, logs 16/17 — 2026-11-21](ITEMMANAGER_RESTART_PERSISTENCE_LOG16_17.md) — save/full-stop/fresh-load succeeds; stale ItemRecords in physically empty Companion bag slots remain an open reconciliation issue.
- [Deepfrost Cognac Ground Loot / InstanceId eligibility — 2026-11-17](ITEMMANAGER_DEEPFROST_COGNAC_2026-11-17.md) — resolved and runtime-confirmed by the project owner.

## Historical

- [ItemManager Logs 67, 69 and 73 — 2026-11-13](ITEMMANAGER_LOG67_69_73_2026-11-13.md) — tied to the 2026-11-13 Smali baseline; retain as evidence history, not current source truth.
- [Stackable InstanceId guard v1](ITEMMANAGER_NO_STACKABLE_INSTANCEID_GUARD_v1.md) — historical patch audit; consult current source before reusing implementation details.

Historical audits must not be silently rewritten. When new evidence supersedes an old conclusion, update the current status documents and add a new dated audit.
