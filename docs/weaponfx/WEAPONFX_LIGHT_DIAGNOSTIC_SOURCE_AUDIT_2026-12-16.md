# WeaponFX Light Diagnostic Source Audit — 2026-12-16

## Exact source baseline

- User-supplied archive: `EK ENB 3.0_src.zip`
- SHA-256: `908727cf6c2689356fa095435c6d616c394cbebc33bae963020538579926ec3b`
- ZIP entries: 5,102
- ZIP CRC: passed (`ZipFile.testzip() == None`)
- Scope: static inspection with Python. No Smali edits, assembly, APK build, install or device test.

## Verified source facts

### MapLight

Source: `smali/net/fdgames/TiledMap/Objects/MapLight.smali`

Fields confirmed in this archive:

- `public destroy:Z`
- `destructionTime:F`
- `public light:Lc/d;`
- `public nocturnal:Z`
- `owner:Lnet/fdgames/GameEntities/MapObject;`
- `owner_id:I`
- `radius:I`, `targetradius:I`
- `type:Lnet/fdgames/TiledMap/Objects/MapLight$lightType;`
- `x:I`, `y:I`
- `isoX:F`, `isoY:F`, `lastUpdate:F`

Methods confirmed: constructors `<init>(IILjava/lang/String;IFZ)V`, `<init>(ILjava/lang/String;IFZ)V`; update `a()V`; position setter `a(II)V`; PointLight creation `a(Lc/f;)V`.

Important access correction: several fields are package-private, not public. A helper in `net.fdgames.mod.weaponfx.runtime` cannot directly read them. A same-package diagnostic bridge or narrow accessors are required. The helper must not assume `owner_id` is a unique light-instance ID.

### Map source list

Source: `smali/e/a/c/b.smali` (class `Le/a/c/b;`).

- Static current-map accessor: `q()Le/a/c/b;`.
- Map light collection: field `F:Ljava/util/ArrayList;`.
- TMX load method: `a(Ljava/lang/String;)V`.
- The loader assigns/reinitializes `F` and constructs `MapLight` instances in this class.

The current archive confirms the collection and loader signatures. It does not by itself prove that every dynamic light creation path has been fully enumerated.

### RayHandler

Source: `smali/c/f.smali` (class `Lc/f;`).

- Light arrays `f` and `g` are package-private `com.badlogic.gdx.utils.a`.
- Ambient color field `e:Lcom/badlogic/gdx/graphics/Color;`.
- Public accessors: `getWeaponFXAmbientColor()Color` and `getWeaponFXLocalLightBrightness(FF)F`.
- Private sampler: `sampleWeaponFXLightArray(Array,FF)F`.
- The sampler checks `Lc/b;->weaponFXOwned:Z`.

A WeaponFX-package helper cannot safely read `f/g` directly. If raw array membership is required, add a minimal bridge inside `Lc/f;` or expose a purpose-built diagnostic snapshot. Do not use reflection or alter lighting behavior.

### Main menu

Source: `smali/e/a/b/e.smali` (class `Le/a/b/e;`).

The class has lifecycle methods `a()V`, `b()V`, `pause()V`, `resume()V`, plus static methods `c()`, `g()`, `h()`, `i()`, `j()`. This inventory alone does not establish which method is the definitive transition-to-main-menu stop point. Before inserting the stop hook, inspect the complete bodies and callers of `a()V` and `b()V`, then confirm the actual screen transition path. Earlier statements identifying `a()V` as definitely `show()` must be treated as provisional until that call-chain check is complete.

## Diagnostic design constraints

- Start one session after a gameplay map has successfully become active, not merely when a TMX parser begins loading.
- Continue across in-game location transitions; record map changes as events.
- Stop only when the game actually transitions to the main menu.
- Capture player position; MapLight state; associated PointLight state; RayHandler membership in both arrays; ambient color; local-light sample; and WeaponFX profile outputs.
- Distinguish source existence, PointLight existence, RayHandler registration, alpha zero, out-of-range update suppression, destruction and removal.
- Give each observed MapLight a diagnostic session ID. Do not reuse `owner_id` as a unique ID.
- Rate-limit periodic snapshots and write only state changes where possible. Avoid file I/O on every render frame.
- Preserve gameplay lighting exactly. Diagnostic hooks must not mutate colors, radius, alpha, ownership or collection membership.
- Prefer an existing verified log directory only after checking its exact path and file API in this archive. Do not assume a prior logger's path or lifecycle is suitable for a buffered session.

## Current status and next work

**No diagnostic patch has been created.** The previous dialogue established a plausible architecture but did not implement it. Do not install or describe a diagnostic ZIP as available.

Next source-inspection steps:
1. Read the complete `GameLevelRenderer` and actual gameplay screen update methods; identify a stable active-map/player context.
2. Trace the full call chain into `Le/a/b/e;->a()V` and `b()V` and identify the definitive main-menu transition.
3. Inspect `PointLight` (`Lc/b;`, `Lc/d;`, `Lc/e;`) exact color/position/radius/active fields and lifecycle.
4. Verify the existing file logger's path, permissions and append/flush semantics.
5. Implement a small diagnostic helper plus only the necessary same-package bridges/hooks.
6. Run Python static checks: exact signatures, method boundaries, labels/branches, register limits including compact invoke windows, literals, duplicate classes/methods, ZIP CRC.
7. Package only changed/new Smali files plus README. No claim of assembly/build/device validation unless actually performed.

## Session stop criterion

The user explicitly selected **returning to the main menu** as the diagnostic stop point. This requirement remains authoritative. A map transition is not a stop event.


## Diagnostic collector implementation — v0.1 candidate (2026-12-16)

The follow-on implementation is recorded in [WeaponFX Light Diagnostic Collector v0.1](WEAPONFX_LIGHT_DIAGNOSTIC_COLLECTOR_V0_1_2026-12-16.md).

- Exact baseline SHA verified: `908727cf6c2689356fa095435c6d616c394cbebc33bae963020538579926ec3b`.
- Patch SHA: `4d01df0b7f5df5df8efb3bf7096d9775fdd3251129caebe8686557737e0c9784`.
- Added a throttled collector, same-package MapLight and RayHandler bridges, dedicated logger gate, gameplay-render start hook and MainMenuScreen.show() stop hook.
- Collection includes player raw/isometric coordinates, MapLight state and owner identity, associated PointLight RGBA/radii/flags, RayHandler f/g membership, ambient RGBA, local brightness and WeaponFX profile outputs.
- Session persists through map changes and stops only on actual main-menu show while active.
- Python static validation passed, including method/label/register/invoke checks, custom references and ZIP CRC.
- No Smali assembly, APK build/install or device test. This remains a candidate pending user-side build and runtime capture.


## Runtime capture review — 2026-12-16 (supersedes candidate-only runtime status)

User-supplied logs confirm that Collector v0.1 executed in game: 98 snapshots over approximately 99.936 seconds, map transitions were retained within one session, and `SESSION_STOP reason=MAIN_MENU` was recorded. This confirms runtime execution and the stop criterion; the APK was built/run by the user and was not independently reproduced here.

- 750 MapLight records were captured. Every associated PointLight identity was found in RayHandler array F in the same snapshot; G_count remained zero.
- Lannegar normally exposed 9 MapLights. The Northwest Sagar Forest exposed 0 MapLights. Transient FLASH_RED projectile entries briefly increased counts.
- A WeaponFX-owned PointLight was present in 93/98 snapshots and remained registered through the tested map transition.
- The captured FX log has Fire and Cold diagnostics but no Spirit runtime marker. The RayHandler snapshots contain no champagne-gold Spirit environment light matching the source runtime's expected RGB/base alpha/radius behavior. Thus this run does not demonstrate that SpiritEnvironmentLightRuntime was reached; do not tune its radius/alpha based on this capture.
- The Fire log has one later `RayHandler is NULL` message after a successful construction/position/distance sequence. Keep it as a separate lifecycle observation; it does not prove permanent loss of the collector-observed owned light.
- The adaptive local-brightness sample intentionally excludes WeaponFX-owned lights. It measures nearby world/map illumination, not the weapon light's own contribution. Collector profile values are sampled at the player coordinate, while Spirit's runtime uses the WFXM weapon centroid.

Detailed results and next test gate: [WeaponFX Light Diagnostic Runtime Capture Review](WEAPONFX_LIGHT_DIAGNOSTIC_RUNTIME_CAPTURE_REVIEW_2026-12-16.md).

**Next:** run with a confirmed Spirit-profile weapon, verify the `WeaponFX SPIRIT v0.5.2...` draw marker, then check for the champagne-gold environment PointLight in RayHandler. No code patch is justified by the present logs alone.
