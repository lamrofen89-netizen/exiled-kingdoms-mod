# WeaponFX Light Diagnostic Runtime Capture Review — 2026-12-16

## Scope

Reviewed the user-supplied runtime logs from the 2026-12-16 test:
- `item_manager_debug_1.txt`: Light Diagnostic Collector output, 1,046 lines / 482,100 bytes; SHA-256 `bd8bd7eefacca0b2e83fe7579e862209a0ad3ca344436eb50f96dbece0aaa801`.
- Main game log: startup, saved-game load, map transitions and return to main menu.
- `WeaponEnchantmentFX_log.txt`: effect dispatch, Fire light and Cold profile diagnostics.
- `ArbenosDiag.txt`: 32,924 `EFFECT_STATE ... active=false` records; no PointLight/RayHandler data.
- Owner migration log: ItemOwnerRegistry migration snapshots; unrelated to WeaponFX lighting.

Raw logs are not committed.

## Collector runtime confirmation

The v0.1 collector executed in game:
- `SESSION_START` recorded.
- 98 snapshots over approximately 99.936 seconds.
- `SESSION_STOP reason=MAIN_MENU` recorded after the final snapshot.
- The collector continued through map transitions and stopped at the selected main-menu boundary.
- The main game log independently shows the game loading H10, transitioning to H11 and back, then returning to Main Menu.

This confirms runtime execution of the diagnostic code and its session boundary behavior. The APK was built/run by the user; no APK or build was independently reproduced in this environment.

## MapLight and RayHandler findings

Across the 98 snapshots:
- Lannegar: 83 snapshots; normally 9 MapLights.
- Northwest Sagar Forest (`virtutes`): 15 snapshots; 0 MapLights.
- Two transient Lannegar snapshots show 10 and 11 MapLights due to `FLASH_RED` entries.
- 750 MapLight records were captured. Every associated MapLight PointLight identity was present in RayHandler array `F` in the same snapshot.
- RayHandler `G_count` remained 0.
- RayHandler `F` contained the expected map lights plus WeaponFX-owned and transient projectile lights. No orphaned MapLight-to-PointLight association was observed in this run.

Observed MapLight types: 747 `TORCH` records and 3 `FLASH_RED` records. Two FLASH_RED records identify a Projectile owner. The extra entries explain temporary increases in MapLight/F counts; they are not evidence of leaked static map lights.

## WeaponFX-owned PointLight observations

A `weaponFXOwned=true` PointLight was present in 93 of 98 snapshots. It remained visible in RayHandler after the transition to the forest map, where the map itself had no MapLights.

Two observed color families:
- Warm orange: RGB `1.0, 0.56, 0.2`, alpha approximately 0.11–0.14, radius getter approximately 32–44.
- Blue: RGB `0.28, 0.7, 1.0`, alpha 0.55, radius getter 22. The same blue PointLight identity persisted through the final 13 snapshots.

The collector does not record the owning runtime/class for a WeaponFX-owned PointLight, so the colors alone must not be used to assign an effect name.

## Spirit environment light was not demonstrated

The exact source archive used for the diagnostic patch contains `WeaponFXSpiritEnvironmentLightRuntime`. Its expected source properties are:
- champagne-gold RGB `1.0, 0.78, 0.48`;
- base alpha 0.14, subsequently scaled by `worldLightScale`;
- radius derived from weapon draw dimensions, clamped to 64–104 before adaptive scaling;
- creation/update invoked from `WeaponFXSpiritRuntime.draw()` after the mask/pixel prerequisites pass.

The captured RayHandler snapshots do not show a PointLight with those expected Spirit environment-light properties. The blue light (radius getter 22, alpha 0.55) is not a match. The supplied `WeaponEnchantmentFX_log.txt` contains Fire and Cold diagnostics but no `SPIRIT` runtime marker. Therefore this run does **not** prove that the Spirit renderer or its environment-light hook was reached. It is not yet evidence that Spirit's light is too weak; the Spirit light may simply not have been instantiated in this test.

Next Spirit test must use a weapon with the Spirit profile and confirm the `WeaponFX SPIRIT v0.5.2...` marker in `WeaponEnchantmentFX_log.txt`. Then inspect whether the champagne-gold PointLight appears in RayHandler and whether its radius/alpha follow the source formula. Do not tune Spirit radius or alpha before that gate is confirmed.

## Adaptive profile interpretation

The collector's `localBrightness` sample uses `getWeaponFXLocalLightBrightness`, which excludes WeaponFX-owned lights. This is deliberate self-light-feedback avoidance: the value describes nearby world/map illumination, not the contribution of the weapon's own PointLight.

The collector's `worldLightScaleAtPlayer` is sampled at the player's diagnostic coordinates. Spirit's environment runtime calls `worldLightScale(x,y)` at the WFXM weapon centroid. These are different sample points and should not be expected to match exactly. The captured values are consistent with the profile formula: local brightness lowers the world-light scale only when that local response is below the ambient scale.

## Separate Fire observation

The supplied FX log records:
- Fire `updateFromMask` reached.
- RayHandler was available.
- PointLight constructor, position update and distance update returned.
- A later `RayHandler is NULL; cannot create light` message also occurred.

This is evidence of at least one transient null-handler path in the Fire diagnostic stream, not proof that the collector's observed owned light was permanently lost. The collector continued to see a WeaponFX-owned light in RayHandler. Keep this as a separate lifecycle item; do not merge it with the unconfirmed Spirit test.

## Other logs

- `ArbenosDiag.txt` contains only repeated `EFFECT_STATE ... active=false` records. It does not expose light creation, registration, color, radius or map membership and cannot answer the Spirit lighting question.
- The owner migration log contains ItemOwnerRegistry identity snapshots and is unrelated to RayHandler/WeaponFX light lifecycle.

## Conclusion and next action

1. The Light Diagnostic Collector v0.1 ran successfully and its main-menu stop criterion is runtime-confirmed.
2. MapLight-to-RayHandler registration was consistent in all captured snapshots.
3. A WeaponFX-owned PointLight survived the tested map transition.
4. The captured run did not demonstrate Spirit environment-light creation. Confirm Spirit dispatch first; only then evaluate its actual radius, alpha and environmental contribution.
5. Keep the Fire null-handler message as a separate investigation item.

No code patch was made from these logs. No raw logs or APKs were committed.
