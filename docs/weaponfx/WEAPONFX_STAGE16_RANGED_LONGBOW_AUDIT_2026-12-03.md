# WeaponFX Stage 16 — ranged weapon / longbow animation audit (2026-12-03)

## Latest melee diagnostic log
User supplied a new `WeaponEnchantmentFX_log.txt` after walking and attacking in all directions.
- SHA-256: `dc7a5ec003b8a2d77fac5fb5b2dc6ecd801dad71e21bd42f9ba25222624e840f`
- 61 lines, 24 `FXUV` records.
- All 24 records still resolve to `spriteIndex=2`, texture 1260×1540, region 140×140.
- All recorded U and V endpoints ascend (`U2 > U`, `V2 > V`). No descending-U or descending-V sample was captured.
- Negative destination width is present (e.g. `dst=1083,-150,-140,140`), but UV endpoints still ascend. This confirms signed destination handling, not UV mirroring.
- The diagnostic output contains no facing/action labels, so the file cannot prove which animation frames or facing variants were observed. It does show the probe remained on its existing male zweihander asset gate.
- No fault is inferred from this result. The next diagnostic should broaden asset identification rather than asking the user to repeat the same movement test.

## Verified ranged sprite inventory
Reopened `composite.zip` (SHA-256 `6606bb74b4da4b21bd80ab7a0f8a0d108c1ead31574381bd4004eba45ab5f797`) and inspected the actual RGBA assets with Python/Pillow.

### Longbow actor and weapon layers
- `composite/male_naked_ranged.png`: 560×700 RGBA; 4 columns × 5 rows; 20 frames of 140×140. All 20 cells contain nonzero alpha.
- `composite/male_mainhand_longbow_ranged.png`: 560×700 RGBA; same 4×5 / 20-frame layout. All 20 cells contain nonzero alpha.
- These are distinct source sheets: actor body and bow are separate visual layers with corresponding 4×5 frame coordinates. This is the correct starting point for the ranged animation audit.
- `composite/male_mainhand_longbow.png` also exists at 1260×1540, a 9×11 / 99-cell composite sheet. Do not confuse this standard mainhand sheet with the dedicated ranged overlay.
- Other ranged weapon overlays use the same 560×700 4×5 layout: `male_mainhand_shortbow_ranged.png`, `male_mainhand_greatbow_ranged.png`, and `male_mainhand_crossbow_ranged.png`. All 20 cells in each inspected sheet contain nonzero alpha.

### Projectile is a separate runtime object
The accepted Smali source contains `Projectile.smali`. Existing Stage 3 tracing established that `Projectile` takes its sprite identifier from `WeaponStats.sprite`, then resolves it through the projectile atlas (`Assets.i(String)` / `projectiles.findRegion(name)`). Therefore the arrow/projectile is not part of the bow's 4×5 weapon overlay sheet; it is a separate moving sprite with its own draw path and transform.
- The bow overlay is attached to the actor's ranged animation; the arrow travels independently after release.
- The Stage 16 bundle does not claim that every bow uses the same projectile region. The actual `WeaponStats.sprite` must be read from the selected test weapon at runtime/data level.

## Runtime implications
- Existing `Character.a(Batch)` draws the actor's current `GameAssets.a` TextureRegion collection and invokes `WeaponFXLayerProbe.inspect(...)` after the draw. There are two probe call sites in the method: the normal destination path and the negative-width draw path.
- Current diagnostic output still identifies only the male zweihander gate (`spriteIndex=2`, 1260×1540). It is not yet a ranged-weapon diagnostic and does not establish the index or identity of `male_mainhand_longbow_ranged`.
- A ranged test therefore needs a separate diagnostic candidate that identifies the ranged bow layer by verified asset identity and 560×700 texture dimensions, not merely by reusing the melee 1260×1540 / 9×11 assumptions.
- The probe should record: asset key or stable texture identity, texture dimensions, region dimensions, U/V/U2/V2, decoded 4×5 row/column, destination rectangle and sign, actor state, facing, and a bounded frame sample counter.
- The arrow's projectile draw should be traced separately. Do not bind a weapon-mounted effect to the projectile sprite as if it were the bow geometry.

## Recommended test setup
Use a male character equipped with a normal longbow whose actual overlay resolves to `male_mainhand_longbow_ranged`.
1. Capture the ranged actor/body sheet and bow overlay while idle/ready.
2. Trigger a ranged attack in each of the eight directions and capture the draw records through the full release animation.
3. Record the separate projectile sprite from spawn to impact.
4. Verify whether the bow overlay remains on the 4×5 grid for every facing or whether some facings use a mirrored destination rectangle.
5. Keep the 9×11 `male_mainhand_longbow.png` as a separate comparison target; do not merge its frame indices with the 4×5 ranged sheet.

## Acceptance criteria for next stage
- At least one log record identifies the bow overlay unambiguously, with 560×700 texture and 140×140 region.
- The 20 ranged cells decode to 4×5 coordinates and agree with the source sheet.
- Actor body, bow overlay, and projectile are identified as three distinct render components/paths.
- Directional mirror behavior is determined from both UV endpoints and destination signs.
- No runtime change is accepted until the bow overlay's draw transform and projectile path are independently understood.

## Status
Python/Pillow asset inspection and static Smali source inspection only. No Smali or Java changes, APK build, or device test by the assistant.
