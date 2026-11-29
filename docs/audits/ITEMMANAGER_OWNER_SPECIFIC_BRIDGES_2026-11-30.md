# Owner-specific Bridge Follow-up — 2026-11-30

## Baseline

`EK ENB 3.0_src.zip`, SHA-256 `2490d16f53463284a9688dda85259d3f4c56a3467b73264b825474d08c39327c`, 5,018 ZIP entries / 4,795 Smali files, CRC PASS.

## Owner key review

Static key construction:
- Hero: `HERO:PLAYER`
- Companion: `COMPANION:<spawn_id>`
- Ground Loot: `GROUND_LOOT:<CurrentLevel>:<Loot.uniqueID>`
- Map Container: `MAP_CONTAINER:<CurrentLevel>:<x>:<y>`
- World Container: `WORLD_CONTAINER:<WorldContainer.id>`
- Lost Backpack: `LOST_BACKPACK:PLAYER`
- Lost Equipment: `LOST_EQUIPMENT:PLAYER`

No confirmed key collision found in this pass.

## Container binding

`ContainerOwnerBindingBridge.bindIfNeeded` is deliberately fail-closed: if an Items object is already bound to a different OwnerToken, it logs `CONTAINER_OWNER_BIND_MISMATCH` and refuses reassignment. This prevents records keyed under the old token from being silently redirected.

Map containers use level+x+y and world containers use their serialized id. Binding hooks are located in MapContainer and WorldContainer methods. No confirmed runtime defect found.

**Open lifecycle risk (not a proven bug):** if the game reuses the exact Items object for a different container key without first unbinding it, this guard will preserve the old token and refuse the new key. Current static source does not prove such object reuse; do not patch or enable logging solely on this hypothesis. If a future owner mismatch log is obtained during a naturally occurring diagnostic session, correlate the object lifecycle and exact key before changing behavior.

## Lost inventory generation

`LostInventoryIdentityBridge.onLoseBegin` clears prior LOST owner records, captures original Hero backpack/equipment objects, binds those exact objects to canonical HERO if needed, and captures physical-source identity context. Recovery reconciles old lost objects and unbinds those that no longer retain valid records. No confirmed defect found.

## Next

Continue call-path review for container object lifecycle, Lost Inventory generation, companion roster replacement and new-game reset. Logging remains disabled by default. No patch prepared in this pass.
