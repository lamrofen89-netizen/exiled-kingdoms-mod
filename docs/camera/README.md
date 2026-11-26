# Camera subsystem — current status and continuation plan

**Updated:** 2026-11-26  
**Source inspected:** newly supplied `smali.zip`  
**Source SHA-256:** `667667ee2147d11895c771d87472844435d4bf0f0ea0216c164738796c4f77ad`  
**Archive:** 4,979 entries; 4,761 Smali files; ZIP CRC/read validation passed.

This page separates the existing user zoom control from the open camera/render-visibility research. Do not treat the two as the same feature.

## 1. Current camera module inventory

The current source contains these files under `smali/net/fdgames/mod/camera/`:

| File | Role |
|---|---|
| `CameraZoomUI.smali` | Builds and installs the zoom controls; owns button visibility and UI integration. |
| `CameraZoomButtonListener.smali` | Button listener for zoom actions. |
| `CameraZoomController.smali` | User zoom factor, step control, reset, and application/restoration against OrthographicCamera. |
| `ZoomSettings.smali` | Persistent enabled/disabled setting, checkbox attach and state handling. |
| `ZoomCheckBoxListener.smali` | Checkbox ChangeListener. |
| `CameraSupplementalNPC.smali` | Supplemental NPC camera/render visibility research helper; separate from the user zoom controller. |

Current file SHA-256 values:

- `CameraSupplementalNPC.smali`: `e4b00e86fe62cef18bf69f67b3403cd4a08b00562445e7c1eceea73e3cd9c218`
- `CameraZoomController.smali`: `3aa104ff256069d4ee458b38c045da63ebac482d3ba52d23fa86d96810013218`
- `CameraZoomUI.smali`: `2940394765aef4f4e3d35549b99cfef327048eb696867dccb32811583fb893a7`
- `CameraZoomButtonListener.smali`: `96f0fa588bb5fe47d26849515467502d4056dbbe54fd2e4addf3943a0cae3be3`
- `ZoomSettings.smali`: `90e83d5c374ddb4bd0c7b1511974f84337b7cee8da6d42e25e1fcd678a25380e`
- `ZoomCheckBoxListener.smali`: `cf0b2adc23c758ab09c79b2419f08600786bb4460b27df4a8901557a755db812`

## 2. User zoom controller — implemented source state

Static source inspection confirms:

- Zoom-out multiplies the user factor by `1.15`, capped at `1.75`.
- Zoom-in divides by `1.15`, floored at `1.0`.
- Reset returns the user factor to `1.0`.
- The applied factor is tracked separately so the controller can restore the native camera zoom by dividing out the previously applied factor.
- `applyUserZoom(camera, mode)` applies only in the supported camera mode and only when the persistent setting is enabled.
- The checkbox setting defaults to enabled and is stored in Preferences under `ek_zoom_mod`, key `enabled`.
- Disabling the setting hides zoom controls and resets the user factor.

The current `ZoomSettings` source uses a concrete cast to AndroidPreferences for `getBoolean`, `putBoolean` and `flush`, avoiding calls through the known-empty `com.badlogic.gdx.m` interface in this target source. This is source-level confirmation only; this document does not claim a new APK build.

## 3. Settings-window layout patch lineage

The user supplied the four successive `CameraZoom_Settings_RightColumn_patch` archives and the latest cumulative source. They were compared programmatically.

| Version | Change | Status |
|---|---|---|
| v1 | First same-row/right alignment attempt; removed the previous nested layout. | Superseded. |
| v2 | Reintroduced the control as a nested Table containing checkbox + label; placed in right column; scale corrected to 1.0; conditional row handling for hidden preceding row. | Superseded by v3/v4. |
| v3 | Label font scale/wrap aligned with the settings labels; checkbox cell enlarged. | Superseded by v4. |
| v4 | Explicit label width calculation `E * 310`, correcting the width-register value that had been overwritten by preceding cell sizing. | **Current source payload exact match.** |

Current `smali/e/a/d/k1.smali` SHA-256: `e3d765f5f1959aef41bdb9701640b5bc4855ce61506bbc18c341fa148a73a266`.

Patch ZIP SHA-256:
- v1: `43470311157712d97f35ff28ad3aa85cb7fbd80ad2dd535e53a883c52b62fee0`
- v2: `24d38441acc7aeb77f88aec25bf6fa336dd4b916e8d1b0b790b55eb7fd31df8a`
- v3: `eb68f792515298e8c14f4a5145bb65e569e8f39f8757a280fa40a7184beb3777`
- v4: `452c7d7704357c0799ee6a9a5d74f155b6e208d0841514f9e7c52b1f0a95a2e2`

The current source `k1.smali` is byte-for-byte identical to v4's payload. Do not install v1-v3 independently. The patch ZIP binaries are user-supplied in the conversation; this registry does not claim that the binary files are hosted in GitHub.

**Runtime status:** The latest user message confirms that tooltip behavior is working after the Java migration and that the project can return to the camera task. The user has not yet supplied a runtime screenshot/explicit acceptance for the v4 right-column checkbox layout in this current checkpoint. Keep the layout status as source-integrated, runtime acceptance not recorded here.

## 4. Java migration checkpoint

The user reports that tooltips work after the Java migration. This is an owner-reported runtime result. It is not an independent build or test performed by this audit.

Camera-related Java migration is not to be reopened as a tooltip regression without new evidence.

## 5. Open camera/render visibility investigation

The current continuation task is **not merely to add more zoom steps**. The prior camera study sought a larger captured/rendered area so that the camera's NPC visibility boundary could be observed and traced.

Known direction from the project conversation:

1. Increase/expand the view in a controlled way to expose a larger area of the camera/render admission boundary.
2. Capture screenshots or diagnostics that show the boundary relative to the visible screen.
3. Trace where NPCs are admitted to rendering/visibility, separately for dynamic and static NPC paths.
4. Establish whether the visibility boundary follows camera viewport/frustum, a fixed world-space admission region, or a separate renderer traversal limit.
5. Only after source evidence, propose a supplemental visibility scan or hook. Do not expand NPC rendering blindly: depth ordering, duplicate draws and performance need to be addressed.

The existing research reference is [Camera Zoom and Render Visibility Research](../research/CAMERA_ZOOM_AND_RENDER_VISIBILITY_RESEARCH.md). It is a research record, not proof that a supplemental draw path is implemented or runtime validated.

## 6. Next work protocol

- Start from this exact current source SHA, unless a newer `smali.zip` is supplied.
- Re-read the camera research document and current `CameraSupplementalNPC.smali` before editing.
- Identify the exact active renderer and call path for NPC visibility.
- Prefer a new helper and a narrow hook; avoid changing native camera logic broadly.
- Use Python for Smali extraction, diffing, register/label validation and patch ZIP checks.
- Any patch ZIP must contain only changed/new files plus README and name the exact source SHA.
- Distinguish static inspection, Apktool build, installation and user runtime confirmation. No unperformed test may be marked complete.

## 7. Boundaries

- Do not merge the camera zoom UI/controller task with the supplemental NPC visibility/render traversal task.
- Do not change tooltip or Java migration code unless a new regression is reported.
- Do not treat the current camera visibility helper as a confirmed working renderer hook without inspecting its current callsites and runtime evidence.


## Camera hook-order audit — current source (2026-11-26)

Direct inspection of `smali/e/a/a/a.smali` (`GameLevelRenderer.a(F)V`) confirms the current user zoom controller is already hooked into the active camera update path:

1. At method entry, `restoreNativeZoom(camera)` removes the previously applied user factor before native camera calculations.
2. The original native camera-follow/zoom logic runs.
3. Immediately before `camera.update()`, the renderer reads the current mode from `GameHUD.p()` and calls `applyUserZoom(camera, mode)`.
4. `CameraZoomController.applyUserZoom` is designed to apply only in mode `0`; it multiplies camera.zoom by the current user factor, then records the factor so it can be removed on the next update.

The source therefore has an explicit, correctly ordered camera-zoom hook. The next step is not to add another hook blindly: runtime-test the existing controls at different factors and confirm that the resulting camera viewport/tile traversal expands as expected. If the visible zoom does not change, trace the native camera update and viewport dimensions against the live call path before editing.

Static source facts: camera `zoom` default initialization is also set to `1.8f` in the renderer's `a()V`; native follow logic in `a(F)V` remains untouched by this user-factor helper. No new build or runtime test was performed during this audit.


## Zoom-button mapping and current runtime test target

Static source audit of `CameraZoomUI.smali` and `CameraZoomButtonListener.smali`:

- `-` is action 0 → `CameraZoomController.zoomOut()`.
- `+` is action 1 → `zoomIn()`.
- `R` is action 2 → `reset()`.
- Buttons are 84×72 stage units, placed at x=402/498/594 with a shared y derived from Stage height minus 190; 45% actor alpha is applied while the touch area remains full.
- Four `-` presses at the current 1.15 multiplier should reach the 1.75 clamp (1.15⁴ ≈ 1.749); this is a calculated test expectation, not a runtime observation.

**Suggested next runtime check:** in the same location and HUD mode 0, capture a screenshot at reset, press `-` four times, capture again, and compare the amount of world area visible. If the view does not materially widen, record the UI response and camera state and trace the update path before patching. Then use the expanded view to locate the native/supplemental NPC boundary. This test is still pending.
