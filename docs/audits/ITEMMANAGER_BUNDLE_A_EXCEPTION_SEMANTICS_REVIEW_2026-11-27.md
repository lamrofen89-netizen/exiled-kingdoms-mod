# ItemManager Bundle A facade exception/commit-order review — 2026-11-27

## Source baseline
`EK ENB 3.0_src(5).zip`, SHA-256 `94fb95d679b70da9dac399132794cec46e6f2218af7e94936f5a5dc2609cb293`.

## Why this review matters
The proposed M-first facade changes monitor order. It must not silently change when canonical mutation, Registry key removal, Items binding insertion/detachment, or diagnostics occur if an operation throws.

## 1. bindItems ordering
Current source sequence:
1. validate non-null Items;
2. VerifyDiagnostic probe;
3. owner lookup;
4. migrate RAW canonical records into stable owner;
5. install Items→OwnerToken binding;
6. return token.

**Important:** binding is installed only after migration. The M-first design must preserve this order:
- M enters;
- R-only resolution phase returns token without installing binding;
- release R;
- M-only migration;
- R-only binding install;
- return token.

If migration throws, Items binding must not have been installed. Do not bind in the first Registry phase.

## 2. clearOwner
Current sequence: resolve owner key; canonical clear if token exists; remove owner-map key; keep Items bindings untouched.

Proposed M-first sequence: R snapshot token; release R; canonical clear under M; R exact-token remove owner key; preserve all Items bindings. If canonical clear throws, key and bindings remain. Exact-token removal prevents delayed cleanup from deleting a replacement token.

## 3. unbindItems
Current sequence: remove requested Items binding; if shared token still has any binding, stop; otherwise clear canonical; then remove owner key only if it still maps to the exact token.

Proposed sequence is the same observable order: R detach requested binding; if another exact binding exists return; M clear canonical; R exact-token owner-key removal. If canonical clear throws, requested binding remains detached while owner key remains. Preserve this partial state.

## 4. clearOwnerType
Current source iterates owner-map tokens of the type: for each token it clears canonical records first, then removes that owner-map entry. Only after owner-map iteration does it remove all type-matching Items bindings, including orphan binding tokens not represented in owners map.

Proposed M-first sequence:
1. R snapshot matching key/token pairs without mutating;
2. release R;
3. for each captured pair, clear canonical under M;
4. after each successful clear, R exact-token remove the captured key;
5. only after the owner-token pass succeeds, R detach every matching-type Items binding, including orphan bindings.

Do not bulk-remove owner keys/bindings before canonical clears. That would change failure behavior and could lose recovery references if canonical clearing/logging throws. The source operation is not atomic on exceptions; preserve its per-token partial progress.

## 5. reset
Public Registry reset currently only clears Registry owner and Items-binding maps; New Game separately resets Manager and seed cache. Bundle B must coordinate the full lifecycle operation, but Bundle A Registry internal reset should not silently claim to reset canonical records/statuses/counter.

## 6. Deterministic model
`ItemManager_BundleA_ExceptionSemantics_Model/model.py` compares source order with proposed M-first order and injects failures:
- clearOwner success and canonical-clear failure;
- shared and last unbind success;
- last-unbind canonical-clear failure;
- clearOwnerType success and failure after first/second owner;
- bind migration failure before Items binding installation.

Result: `PASS checks=9`. Model only; no production Smali/Java or Android runtime execution.

## 7. Implementation constraint
The M facade should retain the full operation sequence while R is entered only for narrow Registry phases. No public R monitor may be held while canonical M operations run. Detached token/key snapshots are safe only because public Registry entrypoints will route through M; source-wide verification is required after patch.

## Validation boundary
No production changes. No Smali assembly, DEX/APK build, installation or runtime test. Model tests check abstract ordering and failure-state equivalence only.
