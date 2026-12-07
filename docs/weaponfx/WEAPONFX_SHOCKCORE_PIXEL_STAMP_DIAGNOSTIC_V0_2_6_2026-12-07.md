# WeaponFX ShockCore v0.2.6 — compact pixel-stamp diagnostic

**Date:** 2026-12-07  
**Status:** patch prepared; awaiting user-side Apktool build and device test  
**Target:** Exiled Kingdoms Android, WeaponFX ShockCore

## User-observed result after v0.2.5

The user confirmed that the supplied in-game screenshot was captured with v0.2.5 installed. Large cyan/turquoise filled, block-like shapes remained around the weapon even though v0.2.5 replaced `WeaponFXIceGlow.drawContourFromMask()` with a no-op.

This proves that the contour pass is not the only source of the visible artifact. It does not by itself prove which remaining draw call produced every cyan pixel.

## Exact source inspected

User-provided archive: `EK ENB 3.0_src.zip`  
SHA-256: `2806f13c602c46a7f202f0263dfa1c42577e1bfaea8835d01b5d291f8c7569a7`

Relevant source files:
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXShockCoreRuntime.smali`
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXGenericLayerRenderer.smali`
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXMaskTransform.smali`
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXShockArcBurstRuntime.smali`

## Confirmed finding in ShockCore

In `WeaponFXShockCoreRuntime.draw()`, every decoded WFXP node was drawn as a rectangular stamp sized to **5.0 × one WFXM cell** in each axis:

- `v7 = cellWidth * 5.0f`
- `v8 = cellHeight * 5.0f`

Every fourth node also received a **2.0 × 2.0 cell** white-hot accent.

The WFXP audit previously recorded that consecutive nodes in each path are adjacent in the 8-neighborhood. Therefore, 5×5 stamps overlap heavily along each path. This is a strong, source-supported explanation for the broad, solid, stepped cyan ribbons/blocks seen in the v0.2.5 screenshot. It is the primary hypothesis to test next, not yet a device-confirmed root cause.

The coordinate mapping itself uses `1/140` per mask cell and centers the stamp around each node. The current evidence does not justify rewriting WFXP decoding, WFXM transforms, or the renderer's weapon rectangle mapping.

## Other Shock layers retained

`WeaponFXGenericLayerRenderer.draw()` dispatches three distinct Shock layers:
1. `WeaponFXIceGlow.drawContourFromMask()` — disabled by v0.2.5.
2. `WeaponFXShockCoreRuntime.draw()` — still active after v0.2.5; contains the oversized 5×5 node stamps.
3. `WeaponFXShockArcBurstRuntime.draw()` — detached Shock micro-arcs v3.11; must be preserved.

The micro-arc layer remains a separate possible contributor to isolated particles, but the oversized core stamp is the most direct match for the contiguous block geometry. Do not disable the entire Shock dispatch.

## v0.2.6 candidate

Archive: `WeaponFX_ShockCore_v0_2_6_CompactPixelStamp.zip`  
SHA-256: `2d1ed0e6db3ce91881c14214cee0d2642ea96022c5c2e15f1573555997fbb2b0`

Contains only:
- `smali/net/fdgames/mod/weaponfx/runtime/WeaponFXShockCoreRuntime.smali`
- `README_SHOCKCORE_V0_2_6.txt`

Changes:
- Cyan core node stamp: 5×5 → 2×2 mask cells.
- White-hot accent: 2×2 → 1×1 mask cell.
- Comments updated to reflect actual dimensions.
- Method signatures, WFXP decoding, frame selection, coordinate mapping, X/Y flips, Batch color restoration, contour isolation, detached Shock micro-arcs, Fire and Cold are unchanged.

The 2×2 core is an intermediate diagnostic size. The earlier 1×1 implementation was documented as visually too thin at normal game scale. Device feedback must determine whether 2×2 is appropriate.

## Static validation performed

- Base ZIP SHA-256 recorded above.
- Patch ZIP CRC test: PASS.
- Patch contains exactly one changed Smali file and one README.
- Smali method directive count: 5 `.method` / 5 `.end method`.
- Branch-target scan: 4 branch references, no unresolved labels.
- Core stamp multipliers confirmed as 2.0f × 2.0f.
- White accent multipliers confirmed as 1.0f × 1.0f.
- No 5.0f multipliers remain in the core/accent stamp sizing blocks.
- No Apktool/Smali assembler was available/run in this environment.

## Not performed / acceptance criteria

Not performed:
- Apktool M assembly;
- APK build or installation;
- runtime test on device;
- visual confirmation that the broad cyan blocks are gone.

User test:
1. Apply v0.2.6 over the v0.2.5 state.
2. Build with Apktool M.
3. Equip the same weapon and repeat the same pose/attack scenario.
4. Capture a screenshot/video of the same view.

Interpretation:
- If broad filled cyan regions collapse into a thin, readable pixel path, the 5×5 overlap hypothesis is supported.
- If the same large blocks remain, isolate `WeaponFXShockArcBurstRuntime` next without changing the core or Fire/Cold.
- If the core becomes too faint, tune the stamp to a measured intermediate size only after checking actual rendered weapon bounds.

## Next engineering step

Do not add glow, branching, or animation until the base core geometry is visually clean. After confirming the compact stamp, build a dedicated contour implementation that traces the actual WFXM boundary rather than scattering large radial stamps across opaque points.
