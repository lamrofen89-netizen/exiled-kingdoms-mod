# ItemManager Bundle A build gate and focused smoke-test protocol — 2026-11-27

## Current candidate

- Source baseline: `EK ENB 3.0_src(5).zip`
- Baseline SHA-256: `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`
- Candidate patch: nine changed Smali files only
- Candidate ZIP SHA-256: `2a5f8772067f6d1da53da68589add537782040978b3ec08db704c8e3a93e822c`
- Static checker v3: 92 targeted methods / 0 errors
- Candidate acceptance: 31 PASS
- Cleanup model: 13 PASS
- Migration/persistence interleaving model: 24 PASS
- Internal helper caller matrix: 18 entries / 0 mismatches
- ZIP integrity: PASS

This is a build candidate, not a built or runtime-tested APK.

## Gate 0 — preserve baseline

1. Keep the currently working APK and source backup untouched.
2. Apply the candidate ZIP to the exact source baseline above.
3. Confirm the patch contains only the nine documented replacement Smali files.
4. Build with Apktool M. Do not proceed to runtime if Smali assembly or APK packaging fails.
5. Record the complete build log and exact Apktool M version.

## Gate 1 — launch and lifecycle smoke tests

| ID | Test | Expected |
|---|---|---|
| L1 | Fresh launch after patch | Game starts; no immediate crash |
| L2 | Load existing save | Save loads normally |
| L3 | New Game/reset path | ItemManager state and Owner Registry reset without crash |
| L4 | Return to title / reload save | No stale owner state observed |

## Gate 2 — identity and owner binding

| ID | Test | Expected |
|---|---|---|
| O1 | Hero backpack/equipment interaction | Hero logical Owner binding remains stable |
| O2 | Companion bag/equipment interaction | Companion Owner remains keyed by spawn identity; no cross-companion state |
| O3 | Ground loot created, picked up, destroyed | Ground Loot owner binds and cleanup completes |
| O4 | Open/close map/world container | Stable container Owner is retained for the same container |
| O5 | Repeated open/close or destroy/recreate lifecycle | No duplicate/stale binding symptom |

## Gate 3 — item identity and status preservation

Use one non-stackable item with an InstanceId and, where available, a status entry.

| ID | Test | Expected |
|---|---|---|
| I1 | Move item between Hero slots | Same InstanceId and statuses |
| I2 | Equip then unequip | Identity/status follow physical item; no duplication |
| I3 | Hero ↔ Companion transfer | Identity remains attached to the item; no duplicated record |
| I4 | Store/retrieve through container | Identity preserved |
| I5 | Drop/pick up | Identity preserved after ground lifecycle |
| I6 | Repeated transfer/swap cycle | No duplicated InstanceId and no lost status |

## Gate 4 — persistence

| ID | Test | Expected |
|---|---|---|
| P1 | Save with tracked non-stackable item/status | Save completes |
| P2 | Load same save | InstanceId and status restored |
| P3 | Save/load after moving item across owners | Owner and slot mapping restored correctly |
| P4 | New Game after previous tracked save | No prior-save ItemManager identity leaks into new session |

## Gate 5 — diagnostic/latency

- Trigger one lifecycle dump and one trace operation if the existing diagnostic controls/path are available.
- Verify logs are written and no crash occurs.
- Note any visible freeze, especially during save/load, container open/close, Ground Loot cleanup, or New Game.
- Do not treat absence of visible freeze as proof that diagnostic I/O under monitor is harmless; the candidate explicitly accepts this latency risk.

## Failure reporting

For each failed test capture:
- test ID;
- exact action sequence;
- full build/runtime log;
- relevant ItemManager diagnostic log;
- whether physical item remains present;
- whether InstanceId/status remains, duplicates, or disappears.

Do not immediately patch a broad subsystem. First classify the failure as build/descriptor, lifecycle/binding, identity transfer, persistence, diagnostic, or unrelated gameplay.

## Acceptance

Bundle A passes the runtime gate only after:
- Apktool M build succeeds on the exact baseline;
- launch and save-load smoke tests pass;
- New Game reset passes;
- focused identity/status tests pass;
- no reproducible crash or severe regression is found.

No build, installation, or runtime result is claimed in this document.