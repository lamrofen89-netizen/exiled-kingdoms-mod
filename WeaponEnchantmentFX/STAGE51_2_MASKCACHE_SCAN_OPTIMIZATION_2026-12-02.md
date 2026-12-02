# Weapon FX Stage51.2 — MaskCache scan optimization

Date: 2026-12-02
Branch: weapon-enchantment-fx

## Finding
Stage51.1's `getOpaquePoints(I)[I` called `isOpaque(III)Z` once for every pixel in both the count and fill passes. Each `isOpaque` call called synchronized `load()`. For a 140x140 frame this could cause up to 39,200 synchronized load checks while constructing one frame's cache on the render thread.

## Change
Stage51.2 replaces those per-pixel method calls with direct packed-bit scanning:
- one `load()` call;
- one data-array read and one frame-base calculation;
- two direct scans of 19,600 bits (count then fill);
- exact-size output array and independent zero-based fill cursor;
- synchronized per-frame cache retained.

Public method signatures and WFXM binary format are unchanged.

## Validation
- Validator: PASS.
- Header and exact binary length: PASS.
- All 1,940,400 mask bits scanned; expected totals 9,730 points, 69 non-empty frames, frame 54 has 171 points.
- Static checks: one pointCache field, one getOpaquePoints method, no per-pixel isOpaque call, zero-based fill cursor, unique local labels.
- ZIP CRC: PASS.
- Archive SHA-256: `99f252a014df145d14828ee5dc02180c815738bddfe214511188d90b2db5dd5b`.

## Scope boundary
This is still a MaskCache replacement component, not a unified gameplay patch. It does not implement particle motion, weapon-layer rendering, Character hook integration, or legacy actor-anchor removal. No Smali assembly, DEX conversion, APK build, install or in-game visual test was performed.
