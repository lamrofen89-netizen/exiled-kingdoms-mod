# WeaponFX Light Diagnostic Collector v0.1 — 2026-12-16

## Baseline and status

- Exact user-supplied source: `EK ENB 3.0_src.zip`
- SHA-256: `908727cf6c2689356fa095435c6d616c394cbebc33bae963020538579926ec3b`
- 5,102 ZIP entries; source ZIP CRC passed.
- Patch: `WeaponFX_Light_Diagnostic_Collector_v0.1.zip`
- Patch SHA-256: `4d01df0b7f5df5df8efb3bf7096d9775fdd3251129caebe8686557737e0c9784`
- Patch contains six Smali files and README.md. Three modified files and three new classes.
- Static Python validation passed. No Smali assembly, Apktool build, APK build/install or device test was performed. Candidate only, not runtime-accepted.

## Source findings confirmed against this exact archive

### Player and coordinates

- Player accessor: `Lnet/fdgames/GameLevel/GameLevel;->h()Lnet/fdgames/GameEntities/Final/Player;`.
- Player coordinates are inherited public `MapObject.x:I` and `MapObject.y:I`.
- MapLight's coordinate setter `MapLight.a(II)V` computes:
  - `isoX = x + y - 64`
  - `isoY = (y - x) / 2`, using integer division before float conversion.
- The collector logs player raw x/y and the same isometric transform as a diagnostic sample point. Runtime coordinate equivalence still requires log/device confirmation.

### PointLight and RayHandler

- `Lc/b;->a` is the live Color, `Lc/b;->l` is internal radius, and `Lc/b;->a()F` returns the scaled radius.
- Positional light coordinates are `Lc/e;->B` (Vector2-like object, fields b/c).
- `weaponFXOwned` marks WeaponFX ownership.
- Raw flags `c,d,e,f,g,h,i` are logged without assigning undocumented meanings.
- RayHandler `Lc/f;` exposes arrays `f/g` and ambient Color `e`. The collector reports each array separately, giving exact membership for each PointLight identity.
- Existing `getWeaponFXLocalLightBrightness(FF)F` is used as a read-only local brightness sample. Its source implementation excludes explicitly WeaponFX-owned lights.
- WeaponFX profile outputs recorded: `ambientScale`, `worldLightScale` at player sample coordinates, `particleScale`, `sheathScale`.

### MapLight

- Current map accessor: `Le/a/c/b;->q()Le/a/c/b;`.
- MapLight list: `Le/a/c/b;->F:Ljava/util/ArrayList;`.
- Logged fields: list index, identity hash, x/y, isoX/isoY, radius, targetradius, owner_id, owner class and identity, type, destroy, nocturnal, destructionTime, lastUpdate, and associated PointLight.
- `owner_id` is not treated as a unique light identity. Session index plus object identity hash are used instead.
- The private MapLight source Color is not accessed; the associated live PointLight RGBA is logged.

### Main-menu stop point

- `Le/a/b/e;` implements the libGDX Screen interface.
- `a()V` is its show callback; `a(F)V` is render; `b()V` is hide.
- The collector starts on gameplay render once Player and current map are available.
- It stops only at the beginning of `Le/a/b/e;->a()V` while a diagnostic session is active.
- Map changes do not stop the session. Initial application startup at the main menu does not create a session.

### Existing file logger

- `ItemStatusDebugLog` writes to `Download/Log_ek/item_manager_debug_N.txt`.
- It selects the next unused numbered file, uses append mode, UTF-8, flush and close, and catches write failures.
- Existing logger defaults to disabled and ordinary `logText()` is Lite-filtered.
- Added a dedicated `diagnosticEnabled` gate and `logDiagnostic(String)`. This allows only explicit diagnostic records through the existing writer; it does not change ordinary logger enabled/verbose flags or remove Lite filtering for other callers.

## Patch contents

Modified:
- `smali/e/a/b/b.smali`: call collector tick at the beginning of gameplay render.
- `smali/e/a/b/e.smali`: stop session at MainMenuScreen.show().
- `smali/net/fdgames/mod/ItemStatusDebugLog.smali`: dedicated diagnostic gate and method; existing writer retained.

New:
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXLightDiagnosticSession.smali`
- `smali/net/fdgames/TiledMap/Objects/MapLightDiagnosticBridge.smali`
- `smali/c/WeaponFXLightDiagnosticBridge.smali`

## Collection cadence and records

- One sampling pass per second.
- Full snapshot is written when any sampled state changes.
- If unchanged, a heartbeat is written every five seconds.
- Final snapshot and `SESSION_STOP reason=MAIN_MENU` are written before disabling the diagnostic gate.
- Each record has a wall-clock timestamp and session ID.

## Non-interference

The collector reads current state only. It does not create/dispose/register/unregister lights, mutate MapLight, change RayHandler arrays, or alter any PointLight color, radius, position or flags. It does not change WeaponFX profiles or effect rendering. File logging is the only intended runtime side effect.

## Python validation

Passed:
- ZIP CRC.
- Smali method boundaries.
- Duplicate method signatures and duplicate labels.
- Branch-target resolution.
- .locals and parameter register bounds.
- Explicit register checks, including the v0-v15 compact-invoke constraint.
- Compact invoke word count.
- Custom field/method references against the exact source archive.
- New class paths checked against the baseline for collisions.

Not performed:
- Smali assembly.
- Apktool/DEX/APK build.
- Install or device runtime test.
- Android external-storage permission verification.

## Install and rollback

Apply only to the exact baseline SHA above. Back up the three modified files, then replace them and add the three new classes. The patch ZIP includes only those six Smali files plus README.md.

Rollback by restoring the three modified files from the exact baseline and deleting the three new classes.

The log will appear under `Download/Log_ek/` as the next available `item_manager_debug_N.txt`. This file can contain other records already routed to ItemStatusDebugLog.



## User runtime capture — 2026-12-16

Collector v0.1 runtime execution is now confirmed by the supplied log `item_manager_debug_1.txt`: 98 snapshots over approximately 99.936 seconds, with a final snapshot and `SESSION_STOP reason=MAIN_MENU`. The session continued through Lannegar ↔ Northwest Sagar Forest transitions.

- 750 MapLight records; every associated PointLight identity was found in RayHandler array F. RayHandler G_count remained zero.
- A WeaponFX-owned PointLight appeared in 93/98 snapshots and remained registered through the tested map transition.
- Spirit environment-light creation was not demonstrated: the FX log contains Fire and Cold diagnostics but no Spirit runtime marker, and the collector did not observe the source runtime's expected champagne-gold Spirit PointLight. Run a confirmed Spirit-profile test before tuning Spirit light radius/alpha.
- Fire's FX log contains a separate later null-RayHandler message after a successful PointLight construction/position/distance sequence. Keep this as a separate lifecycle observation.
- Local brightness excludes WeaponFX-owned lights by design; it measures surrounding world/map light, not the weapon light's own contribution. The collector's profile sample is at player coordinates; Spirit runtime samples at the weapon centroid.

Detailed analysis: [WeaponFX Light Diagnostic Runtime Capture Review](WEAPONFX_LIGHT_DIAGNOSTIC_RUNTIME_CAPTURE_REVIEW_2026-12-16.md).

Runtime execution is confirmed by user-supplied logs. No independent APK build/install was performed here; no code change was made from this capture.
