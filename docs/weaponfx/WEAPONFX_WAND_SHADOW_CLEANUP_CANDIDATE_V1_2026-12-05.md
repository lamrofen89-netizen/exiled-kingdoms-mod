# WeaponFX Wand shadow cleanup candidate v1 — 2026-12-05

## Status

Candidate asset-only patch prepared. Static validation passed. Awaiting in-game test on male and female Wand. No Smali code changed.

## Exact inputs

- Smali/source baseline: user-supplied `EK ENB 3.0_src.zip`, SHA-256 `4c8f12c820362f423deb679e957f6f53a7b274cbc12fe30a48eb8f3b1f91cf10`.
- Runtime asset source: user-supplied `weaponfx.zip`, SHA-256 `9c9933c2ccbb62797ba977d5efa847f65e980ef084f974ef6386a5fcedc94101`.
- Geometry evidence: `WeaponFX_full_results(1).zip`, SHA-256 `f56281f089c1d53d2cd3fd88779f9c11bbe4d4e1917c066e79cfa1c0c28da388`.
- Candidate archive: `WeaponFX_Wand_ShadowCleanup_Candidate_v1.zip`.
- Candidate ZIP SHA-256: `7c78203c6beafe66045e00fce7efc5fb93b26441a60b893d583dc286d1e5d72c`.

## Confirmed data path

- WFXM v1 is a 1-bit-per-pixel mask. Header is 9×11, 140×140 per frame; each frame stores 19,600 bits.
- `WeaponFXGenericMaskCache.getOpaquePoints()` emits one particle sample for every set bit.
- WFXM v1 does not retain EWW point intensity or weight.
- The documented EWW→WFXM batch conversion uses EWW alpha >=56 and retains TXT emission samples. Therefore low-intensity/low-weight candidates can become ordinary binary particle points if their coverage survives the alpha threshold.
- In the male Wand preview, the first frame shows a low-confidence lower marker in the character-shadow region. Its TXT record is (90.5,118.5), intensity 0.05, weight 0.28. A nearby second lower point is (91.5,117.5), intensity 0.09, weight 0.25.
- Female first-frame lower candidates similarly include (84.5,118.5), intensity 0.06, weight 0.30; (92.5,117.5), intensity 0.00, weight 0.23; and (91.5,117.5), intensity 0.02, weight 0.28.

## Conservative filter used

For both Wand masks only, remove TXT points where:

- local Y >= 115; and
- intensity < 0.15.

Coordinates map to WFXM pixels using integer truncation, matching the existing WFXM rasterization. No pixel selected by a retained higher-intensity TXT point was removed. No Smali, renderer, resolver, other weapon mask, or other asset was changed.

## Exact changes

| Asset | Original set bits | Removed | Remaining | Non-empty frames |
|---|---:|---:|---:|---:|
| male_mainhand_wand.wfxm | 637 | 71 | 566 | 62 |
| female_mainhand_wand.wfxm | 950 | 130 | 820 | 65 |

Both files retain the exact original 12-byte WFXM header and 9×11 layout. File sizes remain 242,562 bytes each.

Patched asset SHA-256:
- male: `2b1dc9b18e827941c6549b2ec3cdfcb64b916b03c0a2559ddc09af422f5ed89d`
- female: `a0ff430e0e52f28acaa7f6b987b827e0576e35300f5bd5d29050a938e1233429`

## Validation

- ZIP CRC: PASS.
- Exact two-file patch contents: PASS.
- Header, dimensions, payload size: PASS.
- Changed bit count equals intended filtered-point count: PASS.
- No active frame was emptied: PASS.
- No retained high-intensity TXT point shares a removed pixel: PASS.

## Limitations and test

This is a conservative first candidate, not a final semantic re-authoring of all Wand frames. The threshold is based on the visible shadow-correlated low-confidence points; some genuine low-intensity wand-edge points could also be removed.

Test both genders with Wand equipped:
1. Stand idle and inspect the ground shadow.
2. Walk/run and inspect shadow trails.
3. Cast/use Wand-related animation if available.
4. Confirm sparks remain on the Wand and disappear from the shadow.
5. If shadow sparks remain, do not raise the global cutoff blindly. Capture the runtime screenshot or log and identify the remaining frame/point region. A second pass may need to remove additional low-confidence lower-tail points, including some with intensity >=0.15.

No APK build, install, or runtime test was performed by the assistant.
