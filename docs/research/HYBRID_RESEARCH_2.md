# Hybrid Mod Research Journal — Volume 2

Continuation of the Hybrid-vs-active-mod research. Volume 1 preserves the complete original journal through the first-pass research history. This volume contains combat feedback, rendering, damage and death-lifecycle research, and will be the active continuation.

## Combat feedback, character-effect state and floating combat text (2026-11-17)

Sources: the exact active `smali.zip` and supplied Hybrid `smali_EK_Hybrid.zip` archives. Read-only comparison with Python.

### CharacterEffects is not a safe replacement target

Both archives contain `GameEntities/CharacterSheet/CharacterEffects.smali`, but their state models differ materially.

Active-only state fields include:
- elemental/status flags and bonuses: `cold/coldBonus`, `fire/fireBonus`, `shock/shockBonus`, `spirit/spiritBonus`, `death/deathBonus`;
- additional existing combat flags including `stab`, `stealth`, `stunned`, `slowed`, `shielded`, `speed`.

Hybrid-only fields include:
- `adrenalineCombatAt`, `adrenalineTick`;
- `hardenedExpiresAt`, `hardenedStacks`;
- `ordinaryStun`;
- `secondWindReadyAt`;
- `setState`, `mob`;
- multiple `skill*Visual*`, `skill*Resistance*`, and `skillV2*` transient fields used by its skill/visual architecture.

Some common fields also differ in transient/persistence annotations. The two classes therefore represent divergent combat-state models. Replacing the active class would remove active-only fields and potentially break serialization or existing combat logic. Any future feature must use narrowly scoped hooks/new helper state and preserve the active schema.

### SheetEffects: shared timed-effect container

Both versions contain `SheetEffects` and `SheetEffect`. The container stores timed entries keyed by `SheetEffectType`; adding an effect removes an existing entry of the same type before adding the replacement. The active method names are obfuscated, but the data structure and replacement behavior match the Hybrid implementation in the inspected methods.

The active `SheetEffect$SheetEffectType` is much smaller than Hybrid's enum. Hybrid exposes a broader named type set, while active currently has a limited type set (including XP bonus). This is a potential data-model difference, not evidence of missing visible status icons. No status-icon renderer or HUD status strip was identified from this container alone.

### Hybrid CombatFx: hit flash and camera shake

Hybrid-only named class: `Render/CombatFx.smali` (15,870 bytes; 10 methods). No matching named descriptor exists in active.

Confirmed behavior:
- `onHit(target, attacker, damage, critical)` ignores disabled state, null targets and non-positive damage; records a flash for the target in a WeakHashMap.
- Critical hits use flash intensity 1.0; ordinary hits use 0.65.
- A sufficiently large hit against the player can trigger a camera shake based on damage relative to maximum HP (the inspected branch compares damage × 100 against maxHP × 12).
- `onKill(npc, qualifying)` triggers a shake with amplitude 5.0 and duration 0.35 seconds when enabled and qualifying.
- `drawFlash` applies a temporary silhouette shader/flash while preserving and restoring the Batch shader, blend functions and color.
- Camera shake offsets are applied to the OrthographicCamera and later explicitly removed by `restoreShake`; shake amplitude decays quadratically over its configured duration.
- The helper maintains hit/shake counters, allowing diagnostics/telemetry of triggered effects.

This is a bounded combat-feedback subsystem, but its actual call sites and renderer insertion points must be traced before porting. The active archive has a tiny named `Render/GameLevelRenderer` bridge and a large obfuscated renderer elsewhere; absence of the named CombatFx class does not prove there is no existing hit tint or camera shake under another implementation.

### Hybrid FloatingText

Hybrid has `UI/FloatingText.smali` (11,389 bytes; 7 methods); no exact class descriptor exists in active.

Confirmed behavior:
- Each instance is attached to a map actor ID and caches the actor reference.
- It stores text, primary/secondary colors, size, rise speed, start time and expiry time.
- Position is derived from the map actor's coordinates, then adjusted by a rising Y offset.
- Rise motion and expiration use game-time values; the actor being destroyed also expires the text.
- It computes visible text length while accounting for markup tags, then draws with the game's font/rendering path.
- Text is therefore world-anchored combat/feedback text, not a HUD Stage label.

The active archive may contain an equivalent under an obfuscated name or use a different renderer path. That mapping has not yet been established, so do not classify FloatingText as a confirmed missing feature.

### Hybrid skill visual pipeline is broader than status feedback

Hybrid contains `SkillVisualSystem` (216 KB), `SkillVisualPainter`, `OwnerSkillEffectPainter`, `OwnerSkillEffectTemplate`, and `SkillVisualCue`, plus `CombatFx`. The system queues skill visual cues and renders ground effects, projectiles, character auras, skill effects, foreground and V5 events. This is tied to Hybrid's V2/V3/V5 skill engines and visual profile/catalog assets.

The active archive does not contain these named SkillVisualSystem/Painter classes. However, this is a broad alternate skill-VFX architecture, not a simple status icon feature. It should remain a reference for future visual design rather than be ported as a whole into the active Skills/Schools system.

### Current assessment

| Feature | Finding | Decision |
|---|---|---|
| CharacterEffects model | Both versions differ materially; active has several active-only states | Never replace wholesale |
| SheetEffects timed container | Core add/replace behavior shared | Preserve active; inspect type enum only if needed |
| CombatFx hit flash | Hybrid helper confirmed; active named class absent | Trace active renderer/call sites before considering hook |
| CombatFx camera shake | Hybrid helper confirmed | Candidate only after camera lifecycle audit |
| FloatingText | Hybrid world-anchored text confirmed; active mapping unresolved | Do not call it missing yet |
| SkillVisualSystem | Large Hybrid-specific skill VFX pipeline | Reference only; no wholesale port |

Evidence:
- CONFIRMED: exact field inventories for both CharacterEffects classes; SheetEffects replacement behavior; Hybrid CombatFx hit/kill/flash/shake logic; FloatingText timing/actor anchoring; Hybrid SkillVisualSystem public render/cue APIs.
- UNRESOLVED: active obfuscated equivalents for FloatingText and CombatFx; active hit-flash/camera-shake insertion points; complete status-icon presentation; exact runtime visuals and performance.
- No Smali, assets, APK or gameplay state modified/tested.


## Active FloatingText renderer discovered under obfuscated name (2026-11-17)

This corrects the earlier unresolved classification of Hybrid `FloatingText`: the active project already contains a corresponding implementation. Its class source attribute is preserved as `FloatingText.java`, but its descriptor is obfuscated as `Le/a/d/x;`.

### Active implementation

- Class: `smali/e/a/d/x.smali`, 8,629 bytes, source attribute `FloatingText.java`.
- Constructor: `(int actorId, String text, float duration, Color color, float size, float riseSpeed)`.
- It records game time, computes expiry from duration, resolves the MapActor by actor ID, and stores a map-coordinate object.
- Draw recalculates the actor-relative anchor, applies a rising Y offset, centers text approximately using screen-height scaling and string length, then draws through the shared GameAssets BitmapFont.
- It preserves/restores font cache color and font scale around drawing.
- The active class removes the text when its expiry time is reached or its target actor is absent/destroyed.
- The active renderer manager is `Le/a/a/a;` (source mapping not independently recovered). It stores a list of `Le/a/d/x;` instances, draws them in a Batch pass, removes expired entries, and offsets new texts for the same actor to reduce overlap.
- The manager's add method checks existing texts for the same actor ID, calculates a vertical offset based on existing text positions, and then appends the new entry.
- Many active call sites in `Character.smali` and `SkillActions.smali` create these entries. This confirms FloatingText is actively integrated into damage/combat/gameplay feedback, not merely a dormant class.

### Comparison with Hybrid FloatingText

The active and Hybrid implementations share the core design: actor-ID anchoring, game-time expiry, rising world-space text, and shared BitmapFont rendering. The active implementation therefore already has the feature previously marked unresolved.

Hybrid's implementation stores a cached MapActor reference and a coordinate helper; the active class does likewise. The active renderer manager additionally shows explicit same-actor vertical offsetting to reduce overlap. No evidence from this pass justifies replacing or porting Hybrid FloatingText.

### Renderer descriptor clarification

The active named `net/fdgames/Render/GameLevelRenderer` is only a 1,264-byte stub with four methods; `playEffectOn(MapObject, EffectType, float)` is empty. It is not the main world renderer. The actual active rendering/update pipeline is implemented in obfuscated `Le/a/a/a;`, which owns the OrthographicCamera, particle arrays, world/render resources and FloatingText list.

The active `net/fdgames/Render/EffectType` is also only a stub with a single `CASTING` field. It must not be mistaken for the full Hybrid effect enum.

### CombatFx status refinement

- Active archive contains no `CombatFx` descriptor and no direct references to its methods.
- Hybrid's `GameLevelRenderer` invokes `CombatFx.restoreShake(camera)` during its render/update lifecycle; Hybrid `Character` and related combat paths invoke `CombatFx.onHit/onKill`.
- The active main renderer is obfuscated `Le/a/a/a;`, so the absence of a named `CombatFx` class is not proof that camera shake or hit tint is completely absent. No direct active equivalent was found in the focused search; a camera/render lifecycle trace is still required.
- Therefore CombatFx remains a candidate, while FloatingText is now classified as already implemented.

Evidence:
- CONFIRMED: active `Le/a/d/x` source attribute and constructor signature; actor/time/position/draw/expiry behavior; active `Le/a/a/a` list storage, drawing/removal and same-actor offset logic; active call sites in Character and SkillActions; active GameLevelRenderer stub; Hybrid CombatFx call references.
- INTERPRETATION: active `Le/a/d/x` is the direct obfuscated counterpart of Hybrid FloatingText based on source attribute and matching behavior.
- NOT VERIFIED: exact active camera shake/hit-flash behavior; whether all floating-text call sites are gameplay-reachable in every mode; runtime overlap/visual quality. No code, APK or device test performed.


## Main active renderer camera and combat-feedback audit (2026-11-18)

The exact active archive was rechecked (SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`). The main renderer is confirmed as `Le/a/a/a`, source attribute `GameLevelRenderer.java`, 86,919 bytes and 22 methods.

### Camera ownership and normal movement

Fields:
- `g`: OrthographicCamera.
- `o/p`: current/target map coordinates used by the camera-follow path.
- `f`: temporary Vector3 used by camera drag/translation.
- `m/n`: game-time markers used by renderer fade/transition handling.

The main render method `a(F)`:
- computes the target map coordinate from the selected player/party actor and current HUD mode;
- when not in the relevant free-camera mode, writes the camera position from the target coordinate;
- when free-camera mode is active, applies a HUD-provided horizontal offset and gradually changes zoom toward 0.75 using frame delta;
- clamps/adjusts zoom in separate HUD/desktop branches, then calls `OrthographicCamera.update()`;
- performs normal camera tracking and map-bound checks; no hit-triggered camera offset is present in this render method.

Public `a(int,int)` translates the camera by a relative offset after a map-bound check. Public `b(int,int)` computes and applies a drag displacement, also with a map-bound check. These are explicit navigation/drag operations, not a timed shake system.

A repository-wide case-insensitive search of active Smali for `shake`, `cameraShake`, `screenShake` and `trauma` returned no matches. The active renderer's 22 methods contain no stored shake amplitude/start/duration or restoration offset. This is strong evidence that the inspected active renderer does not implement Hybrid's CombatFx camera-shake model, though an unrelated effect could theoretically manipulate the camera through another route.

### Active renderer effects already present

The renderer owns:
- a pooled `MapParticleEffectPool.MapPooledEffect` collection;
- a pooled `SpriteEffect` collection;
- the `FloatingText` collection described in the previous section;
- the map lighting/render helper and ShapeRenderer.

The render method updates/draws particle effects and sprite effects, frees expired pooled effects, and draws map/actor content through the existing map renderer. Public helpers create particle effects by map coordinate or MapObject, create sprite effects by coordinate/name/duration, and add FloatingText.

This confirms that the active game already has a general particle/sprite effect pipeline. Hybrid CombatFx is not a replacement for that pipeline; it is an additional hit-feedback layer.

### Screen tint/fade is not the same as hit flash

The active renderer has an existing fade/transition path:
- private `g()` calculates a fade factor from game-time markers `m/n`;
- the render method applies a uniform grayscale/alpha Batch color based on this factor;
- level transition and player-death handling adjust renderer color/alpha and HUD state.

This is global scene/level fade behavior. It is not a per-character hit flash and should not be interpreted as one.

### CombatFx comparison status

- Camera shake: no equivalent found in the active main renderer or active Smali name search; Hybrid has a distinct timed shake model with explicit camera offset restoration.
- Per-character hit flash: not yet proven absent. The active renderer delegates map/actor drawing through existing helpers; a full trace of the actor sprite draw path is still required to rule out local tint/flash behavior.
- Existing particle and sprite effects: confirmed active; no need to port Hybrid's general effect pipeline.
- FloatingText: confirmed active counterpart at `Le/a/d/x`.

### Adaptation assessment

If a camera shake is selected later, implement it as a small independent helper around the active renderer's camera lifecycle. It must:
1. capture/restore camera position without accumulating offsets frame to frame;
2. run after normal camera tracking/drag and before camera matrices are consumed;
3. handle level transitions, camera replacement and early returns;
4. use a clearly defined clock (real time or game time) and stop cleanly when disabled;
5. never overwrite the active camera's normal target position.

Do not insert a Hybrid renderer or modify the existing particle/sprite effect collections for this purpose.

Evidence:
- CONFIRMED: active main renderer descriptor/source attribute/size/method count; camera fields and tracking/drag methods; render camera-follow/free-camera/zoom paths; particle and sprite effect collections and helper methods; global fade path; absence of shake-named symbols in active Smali.
- INTERPRETATION: active renderer currently lacks a dedicated camera-shake subsystem; Hybrid CombatFx would add a new visual effect rather than replace an existing active feature.
- NOT VERIFIED: per-character hit flash absence; runtime camera behavior during all HUD modes and level transitions; visual/performance impact. No source, assets, APK or gameplay state modified/tested.


## Active Character sprite draw path and HitFlash insertion-point audit (2026-11-18)

The active archive checksums were revalidated before tracing: active `smali.zip` SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`; Hybrid Smali SHA-256 `02c39aa96cca515cec0f013f0552f889977df87a882132f48995b624811211d1`.

### Active sprite draw ownership

- `MapSprite` declares abstract `a(Batch)` and `a(float)` methods.
- `MapActor` remains abstract and does not implement the Batch draw method.
- The active concrete implementation is `Character.a(Batch)`, inherited by both `Final/NPC` and `Final/Player`.
- Thus NPCs and the player share one Character-level sprite drawing path. This is a narrow, common insertion point for per-character visual treatment, but it is also a high-traffic method and must be modified conservatively.

### Existing Character draw color behavior

The active `Character.a(Batch)`:
1. Draws selected/target-related markers in a separate branch.
2. Obtains the current scene tint from `Le/a/c/a.f()` and applies it to the Batch.
3. Applies global alpha from `GameAssets.b` when it is not 1.0.
4. Iterates the actor's `GameAssets.a` TextureRegion list and draws each region at the actor's calculated map position and size.
5. For the `t0()` condition, it temporarily applies a static semi-transparent black Color (RGBA 0,0,0,0.5) while drawing the sprite regions, then restores the scene tint after the loop.
6. Restores the scene tint when the method finishes.

The base `Character.t0()` returns false. `NPC.t0()` overrides it and returns `CharacterSheet.Y()`; Player does not override it in the inspected active source. This is an existing character-state tint path, not a damage flash.

### HitFlash conclusion and insertion-point caution

- The inspected active Character draw method has no damage timestamp, flash intensity, flash color, or per-hit animation state.
- Its existing Batch color operations are shared with scene tint, global alpha and the NPC-specific dark tint. A HitFlash implementation that simply overwrites Batch color would interfere with those states and could tint all subsequent actors if the prior color is not restored.
- A future implementation should compose the flash with the existing scene tint/alpha, apply it only around the target Character's sprite draw loop, and restore the exact previous Batch color/state even on exceptional or early-return paths.
- No active HitFlash helper or matching named field was found in the Character/NPC/Player draw path inspected. This supports (but does not absolutely prove globally) that Hybrid CombatFx adds a new per-hit sprite effect.

### Hybrid call-path note

Hybrid's `CombatFx.drawFlash` is a rendering helper that must be called around the target actor's sprite draw operation; it is not a standalone Stage overlay. Hybrid's hit/kill event hooks and renderer restore path coordinate the flash and camera shake. The active Character-level draw method is the most direct corresponding sprite path identified so far, but the exact safest hook point and the state-composition implementation still require a prototype-level review before any edit.

Evidence:
- CONFIRMED: active MapSprite abstract draw contract; MapActor abstract status; Character concrete draw implementation inherited by NPC/Player; existing scene tint/global alpha/NPC dark tint and color restoration; base and NPC t0 implementations.
- INTERPRETATION: active code has no per-hit flash in the inspected common Character draw path; Character draw is the narrowest shared insertion point for a future effect.
- NOT VERIFIED: every other actor class outside Character; all unusual draw exits under runtime conditions; visual compositing under all scene tint/global alpha states; runtime behavior. No source, APK or device test performed.


## Hybrid CombatFx hit-flash timing, damage hook and renderer integration audit (2026-11-18)

### Per-hit event source

Hybrid Character.smali calls CombatFx.onHit(target, attacker, damage, critical) from the SkillContactResolution processing path, only when resolved damage is positive. The call is immediately before CombatPassives.afterHitTaken(...) in the same positive-damage branch. The target is the current Character; the attacker is resolved from the source ID and may be null if it does not resolve to a Character.

onHit ignores disabled FX, null targets and non-positive damage. It increments the diagnostic hit counter and replaces the target's WeakHashMap entry with {startTime, intensity}. Ordinary hits use intensity 0.65; critical hits use 1.0. A new hit refreshes the flash rather than accumulating intensity.

### Flash duration and drawing

- The clock is elapsed wall-clock time from System.nanoTime(), normalized to seconds. It is independent of game-time scaling and pause state.
- Flash lifetime is 0.16 seconds. Intensity decays linearly to zero; expired entries are removed from the WeakHashMap when queried by the draw path.
- Character.smali calls CombatFx.drawFlash(batch, this, GameAssets.array, x, y, size, facingLeft) in the common Character sprite-rendering method. The helper redraws the same TextureRegions over the actor, rather than tinting a Stage/UI overlay.
- The helper snapshots the current Batch Shader, blend source/destination functions and Color. It attempts to obtain SkillVisualSystem.silhouetteShader(); if unavailable, it falls back to a lower-alpha blend-only treatment. It restores all three Batch properties on normal completion and in its catch-all exception path.
- With the silhouette Shader, the flash alpha multiplier is 0.85; without it, 0.45. The flash draw uses white RGB and computed alpha. Critical/ordinary distinction is represented by stored intensity.

### Camera shake integration

onHit also conditionally triggers camera shake:
- If the target is the Player, shake is triggered only when damage is at least 12% of the Player's maximum HP. Amplitude is min(7, damage * 30 / maxHP) + 3 and duration is 0.28 seconds.
- If the attacker is the Player and the hit is critical, it requests amplitude 2.5 for 0.16 seconds.
- A qualifying kill invokes CombatFx.onKill(NPC, true) from MobTactics; this requests amplitude 5 for 0.35 seconds.

The shake uses the same System.nanoTime()-based clock. Its envelope is quadratic decay ((1 - elapsed/duration)^2), with sinusoidal X and cosine Y offsets. The Y component is scaled to 0.7. The offset is also multiplied by camera zoom.

The renderer applies the offset to OrthographicCamera.position immediately before camera.update() and subtracts the same offset immediately afterward. This is designed to avoid accumulating positional drift in the camera's persistent position while retaining the shaken camera matrix for the current render pass. A larger new shake replaces a weaker remaining shake; a weaker request is ignored while a stronger envelope remains.

### Porting implications for the active mod

1. The Hybrid event hook is downstream of positive skill-contact damage resolution, not a generic animation callback. This avoids flashing on misses or zero-damage contacts.
2. The active mod's corresponding Character draw path is suitable for a narrow helper call, but its existing scene tint/global alpha/NPC dark tint must be preserved. Hybrid's draw helper snapshots Batch state; a port must additionally verify composition with the active renderer's current tint rather than blindly copying Hybrid's white RGB assignment.
3. Wall-clock timing means pause behavior will match Hybrid only if the active implementation also uses a monotonic real-time clock. Game-time timers would behave differently.
4. Camera shake and sprite flash are independent effects and should remain independently switchable/testable. Camera shake needs careful renderer placement and guaranteed offset restoration.
5. The Hybrid implementation is a reference, not a drop-in patch. Its classes, shader provider and call-site signatures must be checked against the active archive before any port.

Evidence:
- CONFIRMED: Hybrid CombatFx fields and methods; exact Character positive-damage callsite; exact common Character draw callsite; exact MobTactics kill callsite; renderer apply/update/restore sequence; numerical thresholds, intensities, durations and clock source.
- INTERPRETATION: camera matrix retains the temporary shake for the current render pass while the camera's stored position is restored; the implementation appears designed to avoid cumulative drift.
- NOT VERIFIED: whether every onKill caller/qualifying flag covers all intended kill cases; actual visual result and pause behavior on device; shader availability on all target devices; performance impact. No source, APK, assets or gameplay state modified/tested.


## Active HIT dispatch and aggregate HP-loss insertion point audit (2026-11-18)

### Active event chain

The active Character.smali has a two-stage event path:
1. `a(String;ILString;DamageData;)V` stores a non-null DamageData reference in `receivedDamage`, then delegates to `a(String;ILString;)V`.
2. The latter method dispatches the `HIT` event. It checks that `receivedDamage` exists, processes its `damages` list, and routes each Damage component through `Character.a(Damage;IZI)V`.

The per-component processing method calls `CharacterSheet.a(Damage;)I`. In CharacterSheet.smali, that method computes the damage after the applicable type/resistance/protection logic, calls `CharacterStats.a(I)V`, and returns the calculated amount. CharacterStats.a(I)V adds its argument to `missingHP`.

### Existing aggregate measurement

The HIT handler snapshots `CharacterStats.missingHP` before iterating the DamageData.damages list (Character.smali around lines 7294-7300). After the loop, it reads missingHP again and subtracts the earlier value (around lines 7358-7366). The resulting delta is passed to existing PassiveSchoolXP hooks, including onArcherySuccessfulHit, onFuryHit, onCleaveHit, onTwoHandedExpertHit and precision-related hooks.

This is an aggregate delta for the complete HIT event, rather than a per-Damage component result. It is therefore a stronger candidate for a once-per-hit visual event than inserting a call into Character.a(Damage;IZI)V, which can be invoked multiple times for one HIT.

### Candidate HitFlash hook and limits

- Candidate location: immediately after the aggregate missingHP delta is calculated at Character.smali around line 7362, before the existing PassiveSchoolXP calls.
- Candidate condition: positive aggregate delta only (`v13 > 0`). This avoids triggering on an event that did not increase missingHP.
- DamageData.critical is available in receivedDamage and is already read in the same handler for component processing. The attacker/source actor ID is the event's p2 parameter.
- The handler has an earlier invulnerability/vampire-related branch that clears receivedDamage and exits before the aggregate processing path; the candidate hook would not run on that early exit.
- This remains a candidate, not an approved implementation. Verify all paths that mutate missingHP during the HIT event, the meaning of the aggregate delta under healing/absorbs/overkill, and the source actor ID resolution before using it as the flash/shake input.

### Evidence and confidence

- CONFIRMED: overload storing DamageData and delegation; HIT event dispatch; DamageData list iteration; per-component call to Character.a(Damage;IZI)V; CharacterSheet.a(Damage;)I invoking CharacterStats.a(I)V; CharacterStats.a(I)V incrementing missingHP; before/after missingHP reads and subtraction; existing PassiveSchoolXP hooks consuming that delta.
- INTERPRETATION: the delta is the most suitable existing aggregate measure for one HIT event and is a stronger hook point than per-component damage processing.
- NOT VERIFIED: whether every mutation of missingHP during this event is exclusively damage; all special cases involving healing, overkill, shields or multi-target effects; complete source-ID resolution behavior; runtime behavior. No source, APK, assets or gameplay state modified/tested.


## Active missingHP mutation audit and HitFlash delta qualification (2026-11-18)

### Confirmed meaning of the aggregate delta

The active `CharacterStats.a(I)V` method performs `missingHP += argument` without clamping. The active `CharacterSheet.a(Damage;)I` method calculates the post-mitigation value for a Damage component and passes that value to `CharacterStats.a(I)V`. For physical damage (DamageType.b), the method applies the relevant armor/protection calculation and a minimum-damage rule; for other damage types it uses the type resistance path and projectile reduction before updating missingHP.

The HIT handler snapshots missingHP immediately before iterating `receivedDamage.damages`, processes the list, then calculates `afterMissingHP - beforeMissingHP`. Thus a positive delta is an increase in missing HP during the component-processing loop. It is not the raw incoming Damage.hp value and it already reflects the CharacterSheet mitigation calculation.

### Other missingHP mutation paths

A full active Smali reference scan found these additional mutation paths:
- `CharacterStats.d(I)V` subtracts from missingHP and clamps the result to zero. This is a recovery/healing-style operation.
- `CharacterSheet.q(I)V` directly assigns missingHP and caps it at 90% of the value returned by `CharacterSheet.B()`.
- `CharacterSheet` method `s(I)V` (verified from its body around lines 4355-4395) adds a calculated amount to missingHP when its condition is met; it is not called from the inspected HIT damage-component loop.
- Active `Character.smali` has a separate Vampire-weapon helper that reduces the attacker's missingHP by up to 5. It is called from the per-component damage-effect method, but targets the attacker resolved from the source ID, not the receiving Character in the normal attacker/target case.
- `Rules.SkillActions` directly increments missingHP for a special skill/effect path. This is outside the inspected HIT component loop.
- Constructor/load/save paths also assign or restore missingHP; these are not combat damage events.

The aggregate snapshot is taken after an earlier special branch in the HIT handler, and the delta is calculated immediately after the DamageData.damages loop, before the subsequent DamageData.procs loop. Consequently, later proc side effects are not included in this delta. The scan does not prove that every possible unusual self-damage/source-equals-target case is excluded.

### Updated recommendation

The post-loop aggregate delta remains the best current candidate for a once-per-HIT flash trigger, with a positive-delta guard. It represents the increase in missingHP caused during the normal damage-component processing, including mitigation, rather than a raw incoming damage field. However, it should not yet be described as a universal proof of successful hostile damage: source-less damage, self-damage, unusual DamageData composition and lethal-hit lifecycle still need explicit tracing. Critical state is available from `receivedDamage.critical` at this point; source ID is the HIT handler's `p2` argument and must be resolved/validated before camera-shake logic uses it.

Evidence:
- CONFIRMED: CharacterStats.a(I)V arithmetic; CharacterStats.d(I)V healing/clamp; CharacterSheet.a(Damage;)I damage mitigation and missingHP update; all active Smali references to missingHP; aggregate snapshot/delta location; proc processing occurs after the delta.
- INTERPRETATION: positive aggregate delta is a robust measure of missingHP increase during this HIT's Damage list and is preferable to raw Damage.hp.
- NOT VERIFIED: all special self-damage and source-less cases; whether all lethal-hit state transitions occur before or after the aggregate hook; device-level correlation with actual HP bars. No source, APK, assets or gameplay state modified/tested.


## Active NPC death transition, killer classification and reward lifecycle audit (2026-11-18)

### Central state transition

`MapActor.a(ActorState)` is the central state setter: it writes `state`, invokes `W()`, then checks whether the new state is `ActorState.DEAD`. The active mod already has a hook in this method: for an object that is an instance of `Final/NPC`, it calls `PassiveSchoolXP.onFuryNpcDeathObserved(NPC)` after the state field has been set to DEAD. This is a state-transition observation, not a killer attribution event.

`MapActor.E()` is the death-state transition helper. It checks `N()` and, when the actor is not already in a terminal state, calls the central state setter with DEAD and sets `movementBlocked = true`.

### Damage-to-death call chain

The active `Character.a(Damage;IZI)V` per-component damage handler calls the virtual `MapActor.E()` when its lethal-damage path determines that the receiving actor is no longer alive. For an NPC, virtual dispatch first enters `Final/NPC.E()` rather than immediately entering the base implementation.

`Final/NPC.E()` performs NPC death/reward processing. It handles regeneration/immortal/companion-spawn exceptions, updates AI state, clears conversation state, evaluates loot/reward conditions, and ultimately calls `MapActor.E()` via `invoke-super`. The base method then changes the actor state to DEAD through `MapActor.a(ActorState)`, where the existing PassiveSchoolXP death-observation hook runs.

Thus the sequence is: lethal damage component -> virtual MapActor.E() -> NPC.E() reward/death processing -> invoke-super MapActor.E() -> state setter writes DEAD -> PassiveSchoolXP death observer.

### Killer classification

The active Character class has a `killedByNPC` boolean. The per-component damage/death handling path resolves the source actor from the damage source ID (`p2`) through `GameLevel.b(sourceId)` and classifies the source. In the inspected branch, a resolved NPC whose `NPC.P()` returns true is treated as a non-NPC/party-side source for this flag; source ID 1 is also treated as the non-NPC case. Otherwise `killedByNPC` is set true. The flag is consumed by `Final/NPC.E()` when deciding whether normal NPC rewards should be processed, with `alwaysReward` as an exception.

This flag is a coarse reward-eligibility classification, not a durable record of the exact killer object. It does not preserve a killer reference or distinguish Player from companion for visual kill attribution. The source actor is available transiently during damage processing, but the death/reward handler primarily relies on the boolean.

### Consequences for HitFlash and CameraShake

- The central `MapActor.a(ActorState)` hook is already occupied by the existing Fury death observer. It is a useful exactly-once-ish state transition point for observing NPC death, but it cannot by itself decide whether Player, companion, another NPC or environment caused it.
- The per-component damage method knows the source ID and target at the time damage is applied. However, adding a kill effect there risks triggering before the full DamageData list and its aggregate missingHP delta have completed, and could be called more than once for a multi-component hit.
- The aggregate HIT delta remains the safer hit-flash trigger candidate. For kill camera shake, a robust design needs a transient source attribution captured during lethal damage and correlated with the later NPC death transition, with cleanup for nonlethal hits, repeated damage, respawn/recovery and source-less effects.
- Do not use `killedByNPC == false` as proof that the Player personally killed the NPC: the inspected classification includes a companion/party-side path and is designed for reward eligibility.

### Evidence and confidence

- CONFIRMED: MapActor state setter and existing PassiveSchoolXP hook; MapActor.E() base transition; Character per-component lethal path invoking MapActor.E(); NPC.E() override and its invoke-super ordering; `killedByNPC` field reads/writes; source ID resolution through GameLevel.b(int); NPC.P() classification check; NPC reward gate.
- INTERPRETATION: `killedByNPC` is a reward classification rather than a killer identity; the central DEAD setter is appropriate for observing death but not attributing it.
- NOT VERIFIED: exact semantic meaning of NPC.P() without deobfuscation/source cross-check; all source-less and periodic damage paths; all resurrection/respawn edge cases; whether the state setter can be entered by non-lethal scripted transitions. No source, APK, assets or gameplay state modified/tested.


## Active companion classification and non-character damage source audit (2026-11-18)

### Exact meaning of NPC.P()

The active `Final/NPC.P()` returns true only when both conditions hold:
1. The NPC has an AI object whose virtual `AI.b()` returns true.
2. `GameData.party.a(spawn_id, tag)` recognizes the NPC as a party member.

The base `AI.b()` implementation returns false. `CompanionAI.b()` overrides it and returns true. The Party lookup checks the active companion ID, hidden companion ID, and serialized follower entries (matching spawn ID and tag). Therefore `NPC.P()` is specifically a companion/party-member classification, not a generic NPC category.

This confirms the earlier reading of `killedByNPC`: when the source resolves to a companion recognized by `NPC.P()`, the death handler classifies it as party-side/non-hostile for reward eligibility. It still does not retain the exact killer identity.

### HIT producers: projectiles and traps

The active `Projectile` hit paths send the `HIT` message to the target actor using the projectile's `owner_id` as the sender ID. The projectile also tracks `AlreadyHit` to avoid repeatedly hitting the same actor in the relevant projectile path. If `owner_id == 0`, a separate delayed/ownerless branch exists; it must not be assumed to have a valid character attacker.

The active `Trap` hit path sends `HIT` with the trap's triggering actor ID (`p1`) as the sender. Its DamageData is constructed by the trap's `F()` helper. The trap may then apply a separate named effect to the triggering Character. Therefore trap damage can carry the triggering character as message source even though the damage originates from a trap; source ID alone does not necessarily mean the actor personally dealt the damage.

The message transport is generic: GameObject forwards message name, its own actor ID, target actor ID, optional data/float and DamageData to MessageRouter; MessageRouter resolves the target and dispatches the message. The receiving Character's `p2` source parameter is therefore the message sender ID.

### Implications for periodic and environmental damage

- Projectile damage usually has an owner ID, but owner ID 0 has a separate path. Source attribution must explicitly handle zero/unresolved IDs.
- Trap damage uses the triggering actor ID, so a future kill-attribution system should distinguish a trap-mediated HIT from a direct weapon/projectile hit if the visual design cares about that distinction.
- The inspected `DamageData` model contains damage components, proc effects, critical/surprised flags and weapon item ID, but no explicit origin-kind field. DamageData alone cannot distinguish trap, projectile, periodic effect or direct attack.
- This pass did not establish every periodic damage producer. MapEffect, status-effect and scripted damage callsites still need a complete producer-by-producer audit; no claim is made that all source-less or periodic cases are now covered.

### Updated design recommendation

For a future kill shake, do not persist only a boolean. Capture a short-lived attribution record at the actual lethal damage processing point, containing at minimum target NPC identity, resolved source actor ID (or explicit no-source marker), and origin category when known. Correlate it with the subsequent DEAD transition, then clear it on death completion or expiry. Trap and projectile paths demonstrate why source ID and origin category are separate concepts. Keep the existing reward flag and School XP death hook untouched.

Evidence:
- CONFIRMED: NPC.P() body; AI.b() base and CompanionAI override; Party active/hidden/follower matching; projectile HIT sender owner_id and ownerless branch; trap HIT sender p1 and DamageData factory; generic GameObject/MessageRouter sender-target forwarding; DamageData field inventory.
- INTERPRETATION: NPC.P() is a party-companion identity test; trap source ID represents the triggering actor, not necessarily the damage origin.
- NOT VERIFIED: exhaustive periodic/status-effect producer list; exact semantics of every projectile owner_id=0 path; all scripted deaths; runtime kill attribution for trap/periodic damage. No source, APK, assets or gameplay state modified/tested.


## Active MapEffect periodic damage and direct scripted damage paths (2026-11-18)

### MapEffect periodic damage

Active `Helpers/MapEffect` stores `owner_id`, damage amount/type, target list and `timeSinceLastDamage`. Its update method `a(FF)V` runs only when the effect has been drawn and is fully active. It accumulates the first float parameter into its relative state time, then checks whether `timeSinceLastDamage + 0.5 < p2` and whether configured damage is positive. It queries Characters intersecting the effect collision rectangle and filters candidates before applying damage.

For each eligible target it builds a new `DamageData` from the configured damage type and a randomized amount in the range from half the configured damage to the configured damage. Depending on global game flags, the amount can be multiplied by 1.2, multiplied by 0.6, or quartered for the glowing/undead interaction branch.

The critical source distinction is at the end of the target loop:
- If `owner_id > 0` and `GameLevel.d(owner_id)` resolves an object, the effect sends `HIT` to that owner object with target ID and DamageData. The normal message route can then deliver the HIT to the target Character.
- If the owner ID is zero/non-positive or cannot be resolved, the effect directly calls `target.Character.a(Damage;IZI)V` with the generated Damage component. This bypasses the Character HIT event's aggregate before/after missingHP measurement and its PassiveSchoolXP hit hooks.

`MapEffectEntity` supplies the caster ID to the MapEffect constructor as owner_id. A MapEffectEntity's message handler for incoming messages is empty, so the owner object is being used as the sender/relay identity for the outgoing HIT, not as a damage receiver. The static MapEffect manager `e/a/c/c.a(F)V` updates every MapEffect and supplies the current GameData time as the second argument.

### Direct scripted damage

A repository-wide search for calls to `Character.a(Damage;IZI)V` found 13 callsites. Besides the normal Character HIT handler and NPC/Player overrides, direct calls occur in MapEffect and in six consecutive ScriptedAction switch branches (around lines 4098-4280). Those ScriptedAction branches construct Damage objects of multiple DamageType enum values, obtain the current action actor from `CompanionItemUseContext.getTargetOrPlayer()`, resolve its GameObject ID, and apply the Damage directly to the selected Character. These are scripted/action damage paths, not the standard receivedDamage list dispatcher; they can therefore bypass the aggregate HIT delta and do not provide DamageData critical/proc metadata to that dispatcher.

The Character HIT handler itself also invokes `Character.a(Damage;IZI)V` for each component in its DamageData list and for certain proc-generated secondary damage components. Those are internal to the HIT handler and must not be mistaken for separate external periodic producers.

### HitFlash implications

- Hooking only after the aggregate HIT delta will cover normal message-based damage, including MapEffect instances with a resolvable positive owner ID, but it will miss ownerless/unresolved MapEffect damage and direct ScriptedAction damage.
- Hooking only `Character.a(Damage;IZI)V` would see those direct paths, but it is also called once per DamageData component and for secondary proc damage; a naïve hook can create duplicate flashes for one incoming hit.
- A robust design needs two distinct event entry strategies or a central per-target damage-application observer with deduplication/context. It must preserve the normal HIT aggregate hook for once-per-HIT metadata such as critical state and attacker attribution.
- The MapEffect interval is driven by the MapEffect manager's supplied game-time value, not by the CombatFx wall-clock timer. Repeated area damage can occur at intervals and should be treated as separate damage events.

Evidence:
- CONFIRMED: MapEffect constructor fields and caster-to-owner assignment; active/drawn gate; 0.5-second interval check; collision target query; randomized configured damage; global multipliers/quarter-damage branch; owner resolution and HIT dispatch; direct Character damage fallback; MapEffectEntity update/manager call; all 13 direct Character.a(Damage;IZI)V callsites; six ScriptedAction direct-damage branches and source actor resolution.
- INTERPRETATION: ownerless MapEffect and ScriptedAction direct damage bypass the aggregate HIT delta; central damage-method instrumentation would need deduplication to avoid component/proc duplicates.
- NOT VERIFIED: exhaustive MapEffect data row list and which live map effects are damaging in the current asset set; every possible damage producer outside the direct Character method call graph; device timing/visual behavior. No source, APK, assets or gameplay state modified/tested.


## Active CharacterEffects / SheetEffects audit and periodic-damage boundary (2026-11-18)

### CharacterEffects is not a periodic damage scheduler

The active `CharacterEffects` class is a data container for transient combat-state flags and modifiers: rooted, slowed, speed, stunned, evasion, shielded, holy shield, stealth, fury, rage, fatigued, stab, disintegrate, might, bloodlust, poison, fire, cold, shock, death, spirit, duel, flameAura, flurry and rapid_fire, plus their associated bonus values/resistances. Its only two methods beyond construction calculate grouped armor and attack bonuses. It contains no update/tick method, timer, target list, damage factory or direct damage application.

### SheetEffects is a timed metadata collection, not damage-over-time

`SheetEffects` stores `SheetEffect` entries with `type`, `expiration` and `level`. Its getter removes expired entries using `GameData.s()` and searches for a requested type. Its add method replaces an existing effect of the same type and appends the new one. `SheetEffect.a(String)` recognizes only the `xpbonus` token in the inspected active implementation. No Damage object is created or applied by these classes.

Therefore, the names CharacterEffects and SheetEffects should not be interpreted as evidence of a generic status-effect damage engine. In this active version, these classes represent character modifiers and timed metadata; they are not themselves periodic damage producers.

### Damage application boundary clarified

The actual damage component type is `GameEntities/Helpers/Damage`, and the common method descriptor is `Character.a(Helpers.Damage;IZI)V` (not `CharacterSheet/Damage`). The method has overrides in `Final/NPC` and `Final/Player`. Direct external callsites found in the active archive are MapEffect and ScriptedAction; Character's own HIT dispatcher calls the method for each DamageData component and secondary proc components. This confirms that the previous producer audit should be read against the Helpers.Damage descriptor.

### Implications

- No separate periodic tick scheduler was found in CharacterEffects or SheetEffects.
- The current identified external direct-damage producers remain MapEffect and ScriptedAction. Other status/periodic damage producers have not been established by this pass.
- A central hook at `Character.a(Helpers.Damage;IZI)V` still requires an explicit event context/deduplication design because normal HIT dispatch can call it multiple times per message and proc-generated secondary damage can be nested in the same handling path.
- Do not add a blanket damage-over-time subsystem based solely on the CharacterEffects field names; the active code does not support that interpretation.

Evidence:
- CONFIRMED: complete CharacterEffects fields and all three methods; SheetEffects storage/getter/expiry/add behavior; SheetEffect fields and xpbonus string mapping; correct Helpers.Damage descriptor and NPC/Player overrides; external direct-damage callsites in MapEffect and ScriptedAction.
- INTERPRETATION: CharacterEffects and SheetEffects are not periodic damage engines; they do not currently supply a separate status-damage event source.
- NOT VERIFIED: every producer of damage routed through other helper/message methods; whether any periodic damage is encoded in external scripts/data and dispatched through MapEffect or ScriptedAction; exhaustive runtime damage source coverage. No source, APK, assets or gameplay state modified/tested.


## Active DamageData.procs execution, secondary damage and custom StormStrike audit (2026-11-18)

### DamageData and proc data model

`DamageData` owns two independent ArrayLists: `damages` (`Helpers.Damage`) and `procs` (`Helpers.DamageEffect`), plus `critical`, `surprised` and `weapon_item_id`. A DamageEffect stores `type`, `level` and private `chance`. Its `a()Z` method rolls `FDUtils.a(1,100)` and succeeds when the roll is strictly less than `chance` (therefore the actual comparison is `roll < chance`, not `<=`). A chance of 100 is not literally guaranteed because the random result can be 100; a chance of 1 never succeeds with the 1..100 roll. This exact off-by-one behavior should be retained if reproducing the helper.

EffectType enum values are STUN, SLOW, CRUSADER, PARALYZE and EMP. The active HIT handler first processes every Damage component, calculates the aggregate missingHP delta and calls the existing PassiveSchoolXP hooks. Only after that does it check `MapActor.N()` and, if the target is still alive and the proc list is non-empty, iterate the proc list. Each entry independently calls DamageEffect.a() before its effect is applied.

### Proc effect behavior

The active Character HIT handler maps the enum ordinals as follows:
- STUN: records the current effect through the existing PassiveSchoolXP.setCurrentArcheryStunEffect hook, applies `Character.m(level * 2)` and clears the temporary hook context.
- SLOW: applies `Character.d(level * 2 + 3)`.
- CRUSADER: only applies to targets whose CharacterSheet has the `undead` tag; constructs a Spirit Damage component (`DamageType.Spirit`) with `level * 2` and directly calls `Character.a(Damage;IZI)V`.
- PARALYZE: applies `Character.k(level)`.
- EMP: if the Player has the required skill/rank, creates floating combat text, calls `Character.e0()`, directly applies random Death damage (`DamageType.Death`) from 35 through 75, and consumes the corresponding Player skill charge via `CharacterSheet.m(0x3fe)`.

The proc list is processed only after the initial DamageData.damages loop and the aggregate missingHP delta. Therefore the CRUSADER and EMP secondary damage is not included in that aggregate delta or in the existing PassiveSchoolXP hit callbacks. The initial `MapActor.N()` check also means procs are skipped if the primary damage already killed the target. The handler does not re-check N() between every proc entry; subsequent entries may still be visited after an earlier proc's direct damage, although the damage method itself has its own state/death handling.

### Proc creation sources

- Normal weapon/character attack data: `CharacterSheet` builds DamageData and assigns `procs` from `SheetBonus.a(CharacterSheet, weaponType)`.
- Weapon proc metadata: `CharacterInventory.p()` constructs a DamageEffect from weapon/item proc type, level and chance.
- Skill and equipment bonuses: `SheetBonus` constructs STUN and SLOW entries, obtains CRUSADER/PARALYZE entries from `SkillActions.a(I)` / `SkillActions.b(I)`, and includes item proc data. The active mod's Archery hooks wrap selected STUN-effect creation sites but do not replace the proc engine.
- Lightning Bolt special path: `Character` constructs a DamageData with a proc copied from the selected lightning bolt WeaponStats and sends it through the normal projectile/message path.
- Existing custom mod extension: `MyMod.stormStrike(DamageData, Character, Character, int)` is called from the lightning bolt chain path. It modifies the first base Damage amount, may append STUN/PARALYZE/SLOW procs, may heal the caster, and creates additional shock effects/projectiles for nearby hostile NPCs. This is existing active-mod behavior and must not be removed or overwritten during any visual-feedback integration.

### HitFlash and kill-attribution implications

1. The aggregate HIT delta represents only the initial `damages` list, not proc-generated secondary damage. A target may therefore receive additional HP loss after the candidate HitFlash hook has already been called.
2. A proc can cause the final lethal damage after the primary damage phase. Since the initial `N()` gate is checked before proc processing, a target that survives primary damage can die from CRUSADER/EMP secondary damage during the proc loop. The later death transition can therefore occur after the aggregate hit-delta and School XP callbacks.
3. The current aggregate delta remains appropriate for one flash per primary HIT, but it does not represent all HP loss caused by that HIT. If visual design requires the proc damage to produce a separate flash, that should be an explicit secondary-damage event, not an accidental duplicate from the generic Damage method.
4. Kill attribution must remain available through the proc loop as well as the primary Damage loop. A source captured only at the aggregate delta point may be too early if the proc is the lethal component, though the enclosing HIT sender ID remains in the handler parameters.
5. Do not instrument every DamageEffect execution as a hit: STUN/SLOW/PARALYZE are control effects and do not necessarily cause HP loss; CRUSADER/EMP only cause additional damage under their explicit conditions.

Evidence:
- CONFIRMED: DamageData fields and constructors; DamageEffect chance roll and comparison; all five EffectType enum names; exact HIT order (primary damage list -> aggregate delta and PassiveSchoolXP -> alive check -> proc list); per-proc effect mapping and values; proc creation paths in CharacterSheet, SheetBonus, CharacterInventory, SkillActions and Character lightning bolt; MyMod.stormStrike callsite and its mutation/chain behavior.
- INTERPRETATION: the aggregate delta is a primary-damage-only measure; CRUSADER/EMP can cause later HP loss and may be the lethal phase; kill attribution needs to span both phases.
- NOT VERIFIED: device-level proc probability distribution; all data-driven weapon/item rows that select each proc; whether every direct secondary damage path can trigger all death/reward side effects identically. No source, APK, assets or gameplay state modified/tested.


## Active direct Damage application, proc-lethal death and reward-path equivalence audit (2026-11-18)

### Shared damage method owns the lethal transition

The active `Character.a(Helpers.Damage;IZI)V` method applies one Damage component through `CharacterSheet.a(Damage;)I`, then performs the remaining per-component handling. Its lethal branch checks the target's current alive state and relevant regeneration/immortal/party exceptions. When the actor must die, it invokes virtual `MapActor.E()`.

For an NPC target, virtual dispatch enters `Final/NPC.E()`. That method handles companion-spawn, regeneration and immortal exceptions, party removal, AI/conversation cleanup, reward eligibility, loot, XP and statistics, then eventually invokes the base death transition. The base `MapActor.E()` calls `MapActor.a(ActorState.DEAD)` and blocks movement. The active PassiveSchoolXP death observer is invoked by the central state setter after the DEAD state has been written.

The `Final/NPC.a(Helpers.Damage;IZI)V` override calls `invoke-super Character.a(Helpers.Damage;IZI)V` first, then updates NPC aggro/detection state using the source actor ID. It does not replace the shared damage/death implementation. `Final/Player` also has an override, but its behavior must be kept separate from NPC reward semantics.

### Proc-generated damage preserves the enclosing HIT source ID

Inside the active Character HIT handler, each primary Damage component is passed to `Character.a(Damage;IZI)V` with `p2` (the original HIT sender ID), the DamageData critical flag and the existing per-component parameter. Proc-generated CRUSADER and EMP Damage components are also passed to the same method with the original `p2` sender ID, but with critical=false and the final integer argument set to zero.

Therefore, if a proc component is lethal, it still reaches the same Character lethal branch, virtual NPC death override and reward/death pipeline. The source actor ID is not discarded between the primary and proc phases. However, proc damage deliberately does not inherit the original critical flag, and its secondary Damage component is not included in the primary aggregate missingHP delta.

### Direct external damage paths and reward behavior

MapEffect's ownerless fallback and ScriptedAction's direct Damage calls invoke the same virtual `Character.a(Damage;IZI)V` entry point. Consequently, if they cause lethal damage to an NPC, they also enter the common lethal transition and NPC.E() reward processing. Their source IDs and final integer parameters differ by producer and must be traced at each callsite; the fact that the shared damage method is used does not prove that the source represents a direct attacker.

The reward gate in NPC.E() uses `killedByNPC` and `alwaysReward`; the flag is set during the lethal branch based on source resolution/classification. The death observer in MapActor's DEAD state setter sees the completed state transition, but no exact killer reference is stored there.

### Updated architecture conclusions

1. There is a shared damage/death core at `Character.a(Helpers.Damage;IZI)V`; proc, MapEffect fallback and ScriptedAction damage all converge there.
2. Normal HIT has richer context (DamageData critical/procs and aggregate primary-damage delta) and should retain its own once-per-HIT observer.
3. A future visual observer at the shared Damage method can cover direct and proc damage, but must deduplicate primary components, secondary proc components and one enclosing HIT. It also needs to distinguish a component event from a whole attack event.
4. For death effects, a transient source context can be maintained across the complete shared Damage call and consumed at the central DEAD transition. The source ID is available as `p2` in the shared method, including the proc calls; source category/origin still needs producer-specific classification.
5. The existing `NPC.E()` reward and PassiveSchoolXP death-observer logic should remain untouched. Any new observer should be additive and should not infer killer identity from `killedByNPC`.

Evidence:
- CONFIRMED: Character shared Damage method's damage calculation and lethal branch; virtual MapActor.E() call; NPC.E() reward/death logic; NPC Damage override calls super then performs source-based AI detection; HIT primary Damage calls preserve p2 and critical; CRUSADER/EMP secondary Damage calls preserve p2 but set critical false; MapEffect/ScriptedAction direct calls converge on the same virtual method; central DEAD state setter invokes existing PassiveSchoolXP observer.
- INTERPRETATION: all these routes share the same NPC death/reward pipeline when they reach the lethal branch; a scoped source context can correlate component-level lethal damage with the later central DEAD transition.
- NOT VERIFIED: every ScriptedAction caller's semantic source/origin category; Player override edge behavior; runtime timing when NPC.E() triggers nested effects or respawn; all other possible external Damage method producers. No source, APK, assets or gameplay state modified/tested.


## ScriptedAction direct Damage callers: companion item-action context audit (2026-11-18)

**Archive:** active `smali.zip`, SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`. Python inspection only; no Smali edits.

### Six elemental/direct Damage branches

In `net/fdgames/GameLogic/ScriptedAction.smali`, six adjacent switch branches (callsites around lines 4125, 4156, 4187, 4218, 4249, 4280) construct `Helpers.Damage` and invoke `Character.a(Damage, senderId, critical, flags)`.

| Branch | DamageType | Amount | projectile | sender ID |
|---|---|---|---|---|
| `:pswitch_50` | Death | parsed script integer | false | `Le/a/d/y.m().GameObject.m()` |
| `:pswitch_51` | Cold | parsed script integer | false | same |
| `:pswitch_52` | Fire | parsed script integer | false | same |
| `:pswitch_53` | Shock | parsed script integer | false | same |
| `:pswitch_54` | Toxic | parsed script integer | false | same |
| `:pswitch_55` | Normal | parsed script integer | false | same |

The final two call arguments are both the local zero/false register in these branches: critical is false and the final integer flag is zero. These branches do not construct a DamageData/proc list; they apply one Damage object directly.

### Meaning of the actor and sender resolution

- The damaged Character is obtained through `CompanionItemUseContext.getTargetOrPlayer()`.
- That helper returns its temporary `target` when one is set; otherwise it falls back to `Le/a/d/y.m()`.
- `Le/a/d/y.m()` delegates to `Le/a/d/e/h.j()`.
- `h.j()` first asks `GrimoireV5.activeCompanion()`. If a companion grimoire is active, that companion is returned. Otherwise, if the relevant UI actor is visible, it returns the UI's `p` Character field; if hidden, it returns the Player.
- The sender ID is independently read from `y.m()`, then `GameObject.m()`. It is not copied from the temporary `CompanionItemUseContext.target` local.

### Context-setting callers

The active archive has two direct `runActionsSet(actions, character)` callers:
- `CompanionConsumableBridge.smali`: passes the companion Character as the temporary target while running the item's ActionsSet.
- `GrimoireCompanionGearV5.smali`: passes the companion Character while running an item's OnEquip ActionsSet.

Thus, during these companion item/equipment action flows, the Damage receiver is explicitly the passed companion. The sender ID is resolved separately through the UI actor accessor, which prefers the active companion while the companion grimoire is active. Under normal flow these should identify the same companion, but the code does not enforce equality; a stale/different UI selection would make them diverge. This is a real attribution caveat, not proof that divergence occurs in normal gameplay.

### Separate earlier ScriptedAction callsite

A further callsite around line 1193 invokes the NPC-typed overload directly on the NPC instance (`NPC.a(Damage, ...)`). It is in a different script branch: the branch parses a comma-separated payload, matches a MapObject tag, constructs a Normal Damage using a parsed integer, and applies it to that NPC. It is not one of the six companion-context branches above. The exact semantic meaning of the remaining integer arguments should not be inferred beyond their register values without tracing the complete branch inputs.

### Attribution conclusions

- CONFIRMED: all six elemental/direct branches use the shared Damage method and therefore can enter the same lethal NPC death/reward path previously documented.
- CONFIRMED: their DamageType is explicit and can be retained as damage-origin detail; their `projectile` and `critical` values are false.
- CONFIRMED: companion item and OnEquip ActionsSets establish a temporary target Character; the sender ID comes from a separate UI actor lookup.
- INTERPRETATION: in intended companion-grimoire use, the sender ID is expected to resolve to that active companion. Do not treat this as guaranteed solely from the callsite.
- NOT VERIFIED: the complete set of script action names/authoring syntax corresponding to these six switch branches; whether any other caller sets a temporary context around ScriptedAction; runtime behavior if the UI actor and temporary target differ.
- IMPLEMENTATION CONSEQUENCE: a future attribution hook must capture both the actual receiver and the resolved sender ID. It must not substitute the current Player ID or assume that `CompanionItemUseContext.target` is itself the sender. DamageType should be recorded separately from source actor identity.



## Player Damage override and player-death path boundary (2026-11-18)

**Archive:** same active `smali.zip` SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`. Python inspection only; no edits.

- `Final/Player.a(Damage, senderId, critical, flags)` performs only a conditional gender-specific grunt sound before calling `Character.a(Damage, senderId, critical, flags)` via `invoke-super`. It does not replace or bypass the shared damage/death logic.
- The sound condition checks the Damage amount against one twelfth of the Player's max HP when the critical flag is false; when critical is true, it enters the sound branch directly. It then calls the common method.
- `Final/Player.E()` is a separate death override. It performs game-over handling, disables the relevant GPGS update, plays the gender-specific death sound, logs GAME_OVER, sets the died setting, calls GameData.L(), then invokes `MapActor.E()`, followed by renderer cleanup and save handling.
- Base `MapActor.E()` changes actor state to DEAD (unless already dead) and blocks movement.
- The active `MapActor.a(ActorState)` observer previously inspected invokes `PassiveSchoolXP.onFuryNpcDeathObserved(npc)` only after checking that the actor instance is an NPC. The Player is not an NPC, so this observer does not treat Player death as an NPC death event.

### Consequences

- CONFIRMED: Player damage still reaches the same shared Character Damage implementation; the Player override adds sound feedback only.
- CONFIRMED: Player lethal damage dispatches to the Player-specific `E()`, then to base `MapActor.E()`; this is the game-over/save path, not the NPC reward path.
- CONFIRMED: the existing central DEAD observer is explicitly NPC-gated and does not report Player death through its Fury NPC observer.
- IMPLEMENTATION CONSEQUENCE: keep Player death/game-over out of any future NPC kill attribution or NPC CombatFx kill-event accounting. If player damage feedback is needed, hook the shared damage entry or a separate player-specific event without changing `Player.E()` or game-over/save behavior.
- NOT VERIFIED: all non-lethal Player damage feedback and every alternate player death/restore transition; this pass traced the Damage override and lethal E() path only.



## Unified source-attribution matrix: Projectile, Trap and MapEffect (2026-11-18)

**Archive:** active `smali.zip`, SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`. Verified by Python against the archive; no code changes.

### Projectile

- In `Final/Projectile.a(F)V`, collision candidates are resolved to IDs, and the projectile's `owner_id` is resolved through `GameLevel.d(owner_id)` to a MapSprite.
- Projectile type `b` sends one `HIT` to the resolved owner object with the first collision target ID and the projectile's DamageData, then marks the projectile destroyed.
- Projectile type `c` sends `HIT` to each eligible collision target, tracking target IDs in `AlreadyHit` to prevent repeated hits from the same projectile.
- Projectile type `d` invokes `AreaEffects.b(x, y, resolvedOwnerId, explosionID)`; this is an explosion handoff, not a direct HIT at this callsite. Its downstream damage attribution belongs to the AreaEffects path and must be audited separately.
- If owner resolution fails, the inspected branch prints a null-projectile-owner warning and does not apply the ordinary projectile HIT.
- CONFIRMED: the projectile's owner object is the message sender; the collision candidate ID is the target. The projectile type changes whether it hits one target, multiple targets, or delegates to AreaEffects.
- NOT VERIFIED HERE: complete downstream damage/source behavior inside `Rules/AreaEffects`.

### Trap

- `Trap.h(I)V` receives the triggering actor ID as p1 and passes that ID as the target argument of the `HIT` message.
- Trap `owner_id` is used separately: if positive, the trap resolves that ID to a MapSprite and sends HIT through that owner object; if not positive, it sends HIT through the Trap instance itself.
- Trap DamageData is constructed from `damageType` and a randomized amount between half and full `level * dmgPerLevel`, with game-state multipliers applied before randomization. The DamageData critical flag is false.
- The trap's optional `effect` string can also apply a separate slow effect to the triggering Character after the HIT dispatch.
- CONFIRMED: trigger target identity (p1) and trap owner identity (owner_id) are distinct fields and must not be conflated. The trap object can itself be the message sender when owner_id is not positive.
- INTERPRETATION: for player-placed traps, owner_id likely identifies the placing actor; the callsite proves routing through that owner object, but this pass does not establish every owner_id assignment source or the gameplay meaning of every sentinel value.

### MapEffect

- Periodic update runs only after the effect has been drawn, while fully active, when damage > 0, and when the 0.5-second interval threshold has elapsed.
- It queries candidate Character IDs in its collision rectangle. Several effect/tag-specific filters can exclude candidates before damage is built.
- DamageData is built from the MapEffect's configured DamageType and randomized half-to-full damage. Its critical flag is false. Game-state modifiers and a tag-related quarter-damage branch can further alter the amount.
- If `owner_id > 0` and `GameLevel.d(owner_id)` resolves a MapSprite, that object sends `HIT` with the candidate target ID and DamageData.
- Otherwise, the effect directly calls `Character.a(Damage, 0, false, 0)` on the candidate. This bypasses the HIT message path and supplies sender ID zero.
- `MapEffectEntity`'s message handler for the inspected signature is empty; it acts as an owner/relay object at the callsite, not as a separate damage processor.
- CONFIRMED: MapEffect can damage through two distinct routes, with or without a resolved owner. A HIT-only observer misses the ownerless direct-Damage route.
- CONFIRMED: the periodic update is draw-gated; if not drawn, this update method returns before processing damage.
- NOT VERIFIED: every producer/constructor that assigns MapEffect.owner_id and every MapEffect tag-specific behavior; the full producer list remains open.

### Consolidated attribution matrix

| Producer | Message sender / direct Damage sender | Target | Damage payload | Attribution caveat |
|---|---|---|---|---|
| Projectile type b | resolved projectile owner object | first collision candidate | projectile DamageData | owner must resolve |
| Projectile type c | resolved projectile owner object | each eligible collision candidate | projectile DamageData | AlreadyHit suppresses repeat target hits |
| Projectile type d | resolved projectile owner ID passed to AreaEffects | explosion area | delegated by AreaEffects | downstream route not yet traced |
| Trap with owner_id > 0 | resolved trap owner object | triggering actor ID | trap DamageData | owner and trigger actor differ |
| Trap with owner_id <= 0 | Trap object itself | triggering actor ID | trap DamageData | trap object is sender |
| MapEffect with resolvable owner | resolved owner object | candidate in collision rectangle | generated DamageData | HIT path |
| MapEffect without resolvable owner | sender ID 0 in direct Character Damage call | candidate in collision rectangle | generated Damage | bypasses HIT path |
| ScriptedAction six elemental branches | independently resolved UI actor ID | temporary item-action target or fallback actor | one direct Damage | receiver and sender may differ |

### Integration consequences

1. A single HIT hook is insufficient: ownerless MapEffect applies Damage directly.
2. A single shared Damage hook can observe actual HP damage routes, but does not by itself identify producer category (projectile, trap, map effect, script, proc). Preserve a scoped producer context where available.
3. Record separately: receiver object/ID, sender ID (including zero/unknown), producer category, DamageType, and whether the call arrived through HIT or direct Damage.
4. Do not infer trap owner from its triggering actor, or infer MapEffect owner from the target. For projectile type d, do not assume the explosion's later Damage calls retain the projectile's sender without tracing AreaEffects.
5. Keep death/reward processing untouched. Attribution should observe the shared Damage/death path and must not replace existing game logic.



## Projectile explosion handoff into AreaEffects and MapEffectEntity (2026-11-18)

**Archive:** active `smali.zip`, SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`. Python inspection only.

- Projectile type `d` calls `AreaEffects.b(x, y, ownerObject.m(), explosionID)`; the third argument is the resolved projectile owner's GameObject ID.
- `AreaEffects.b(IIILjava/lang/String;)V` creates multiple `MapEffectEntity` instances around the explosion coordinate through its private helper. The helper passes its third integer unchanged as the MapEffectEntity constructor's p3 argument.
- `MapEffectEntity.<init>(IIILjava/lang/String;ZLjava/lang/String;F)V` stores p3 in `caster_id`, then passes that field as the owner argument to `Helpers.MapEffect.<init>(String, x, y, ownerId, ...)`.
- `MapEffect.<init>` stores that argument in `owner_id`. Therefore the projectile owner's identity is propagated through the explosion handoff into the spawned MapEffect entities/effects.
- The AreaEffects helper creates MapEffectEntity objects at a pattern of neighboring coordinates, with different delay ranges. It is not itself the final Damage application method; subsequent MapEffect update logic determines whether configured effect data produces damage and routes it through HIT or direct Damage.
- CONFIRMED: projectile explosion does not lose owner identity at the AreaEffects -> MapEffectEntity -> MapEffect constructor boundary; the original resolved owner ID is passed through as caster/owner.
- INTERPRETATION: this makes the later MapEffect damage attribution consistent with the projectile owner when the MapEffect owner resolves successfully. The MapEffect fallback-to-sender-zero route still applies if that owner cannot be resolved at damage time.
- NOT VERIFIED: every explosionID's Rules/MapEffectData damage configuration and all downstream effect timing/filters. This audit proves identity propagation, not that every spawned explosion visual necessarily deals damage.



## Static environmental MapEffects and complete direct Damage callsite census (2026-11-18)

**Archive:** active `smali.zip`, SHA-256 `229f1af98d660275748f2a32c9493820a20ed2cdcc5f4637a581a0d8a821ecb9`. Python archive scan; no edits.

### Static map/environment effects

- Obfuscated manager `Le/a/c/c;` has source name `MapStaticEffects.java`. It maintains a list and a 96x96 array of `Helpers.MapEffect` references.
- Its update method iterates the list and calls `MapEffect.a(delta, GameData.s())`; its draw method draws the effect stored at a grid coordinate.
- Its tile/tag setup method `a(II,String)` maps environmental tags such as `lava`, `lava_edge`, `lava2` and `gas_weak` to MapEffect IDs. It creates `Helpers.MapEffect(id, x*32, y*32, ownerId=0, fullyActive=true)`, calls `e()`, and stores the object in the manager list/grid.
- Therefore these static environmental effects are another concrete ownerless MapEffect producer. If their MapEffectData entry has damage > 0, the MapEffect owner-resolution branch will use direct Character Damage with sender ID zero. The manager itself does not supply an actor owner.
- CONFIRMED: MapStaticEffects constructs ownerId=0 and activates the effect; this is distinct from projectile-created MapEffectEntity, which carries the projectile owner ID.
- CONDITIONAL: whether a given environment tag actually deals damage depends on the corresponding runtime MapEffectData entry. The active Smali archive contains the parser/classes but not the active rules text, so this pass does not claim exact current-game damage values for those tags.

### MapEffectData schema

- `MapEffectData$MapEffectDataLine.<init>` parses exactly 11 tab-separated columns: id, name, Spanish name, damage integer, DamageType string, range integer, duration float, sprite string, effect string, fade-in float, fade-out float.
- It resolves DamageType through `Helpers.Damage.a(String)`.
- `MapEffectData.a(String)` searches the loaded effects list by ID and returns the matching line or null.
- The Hybrid rules archive available in this conversation contains a `rules/map_effects.txt` with examples such as flames, gas, death clouds, beams and blizzards. This is Hybrid reference data, not proof of the active mod's current MapEffectData values; it must not be copied into active balance assumptions without comparing the actual active rules archive.

### Complete active direct Damage invocation census

A full text scan of the active Smali archive found 13 invocations of the exact instance signature `Character.a(Helpers.Damage;IZI)V`:

- `Final/NPC.smali`: 1 — override delegates to shared Character implementation.
- `Final/Player.smali`: 1 — override delegates to shared Character implementation.
- `Helpers/MapEffect.smali`: 1 — ownerless/fallback direct periodic Damage route.
- `Character.smali`: 4 — internal damage/proc paths, including the central HIT handling and secondary proc damage already analyzed.
- `GameLogic/ScriptedAction.smali`: 6 — elemental/normal direct action branches already analyzed.

This census counts bytecode invoke instructions, not distinct runtime events or unique semantic producers. The Character entries are not four new external source categories; they are internal parts of the common damage/proc pipeline. The six ScriptedAction entries are separate direct script producers. No other exact-signature direct invoke was found in this archive-wide scan.

### Updated integration implications

1. Add `MapStaticEffects` as an ownerless environmental producer category; do not label sender ID 0 as the Player.
2. At the shared Damage boundary, sender ID 0 means unknown/no resolved actor in these inspected routes. Preserve it as zero/unknown rather than guessing an owner.
3. If distinguishing lava, gas, explosion, beam, or blizzard is required, the source context must include the MapEffect ID/tag. DamageType alone is insufficient because many effects can share a type.
4. For static environment MapEffects, capture the effect/tag ID at the MapEffect producer/update boundary or carry a scoped context into the shared Damage call. Avoid a global mutable "last effect" field because multiple effects can update during the same frame.
5. The archive-wide direct-call census gives a bounded list for this signature only. It does not rule out other damage methods, reflective calls, native code, or message-based producers.

