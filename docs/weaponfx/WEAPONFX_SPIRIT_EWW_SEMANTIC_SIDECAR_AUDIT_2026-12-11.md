# WeaponFX Spirit — EWW semantic sidecar audit (2026-12-11)

**Status:** source data inspected and structurally validated; runtime integration is NOT approved yet.  
**User archive:** `WeaponFX_by_Eww.zip`  
**Archive SHA-256:** `4487544901eca1f9a29906092f863f1b14efe41972a8b1157f987b52ee66ad04`  
**Archive integrity:** 208 ZIP entries; Python ZIP read/CRC validation completed for inspected entries.  
**Scope:** eight mainhand datasets: Greatstaff, Mace, Staff and Wand for female and male characters.

## 1. Decision and invariant

The existing WFXM library is frozen and must remain byte-identical. This audit does not modify, regenerate, rename, delete or replace any existing WFXM file.

EWW semantic data is a separate, additive data source. It may later be imported as Spirit sidecar metadata, but only after its source-sheet identity and frame mapping are verified against the exact game assets used by the target build.

**Do not merge EWW data into WFXM. Do not recalculate existing WFXM points from EWW.**

## 2. Archive contents and format

The archive contains:
- `README.md`, `HOW_IT_WORKS.md`;
- `data/weaponfx/index.txt`;
- 90 indexed weapon-sheet datasets;
- matching PNG/TXT data for the indexed sheets;
- Python generator/verification tools under `tools/`;
- Java integration examples under `code/`.

The EWW TXT header format is documented as:

```text
# weaponfx 1 <sheet> <model> <kind> <atlasWxH> cells=<N> src=<md5-prefix>
```

Each frame record has the structure:

```text
col row ax ay w h ox oy tipx tipy lx ly n
x y t weight ...
```

Field meaning, from the archive's `HOW_IT_WORKS.md` and `tools/masks.py`:
- `col,row`: original 140×140 source-sheet cell coordinates.
- `ax,ay,w,h`: crop rectangle in the compact EWW mask atlas.
- `ox,oy`: crop origin inside the original 140×140 frame.
- `tipx,tipy`: selected working-end/tip coordinate in the original frame.
- `lx,ly`: weighted center of the working-end coverage, used as the light anchor.
- `n`: number of emission samples, at most 32.
- each sample stores `x,y,t,weight`; x/y are frame-local sample coordinates, t is longitudinal position and weight is sample coverage weight.

EWW mask PNG channels, as documented by its generator:
- R: weapon-pixel brightness;
- G: longitudinal t coordinate;
- B: glow field;
- A: working-end coverage.

The TXT is therefore semantic metadata, not just a list of particle points. The compact EWW PNG carries additional per-pixel channels that WFXM v1 does not preserve.

## 3. Eight target datasets — structural results

All eight TXT files parsed successfully. Every frame record has the expected number of fields for its declared point count. All parsed x/y emission coordinates are within the 140×140 frame bounds; each frame has no more than 32 points.

| Dataset | Frame records | Total samples | Mean samples/frame | Maximum |
|---|---:|---:|---:|---:|
| Female Greatstaff | 65 | 2,038 | 31.35 | 32 |
| Male Greatstaff | 65 | 1,983 | 30.51 | 32 |
| Female Mace | 64 | 1,829 | 28.58 | 32 |
| Male Mace | 65 | 1,659 | 25.52 | 32 |
| Female Staff | 65 | 1,258 | 19.35 | 30 |
| Male Staff | 65 | 1,214 | 18.68 | 32 |
| Female Wand | 65 | 953 | 14.66 | 23 |
| Male Wand | 62 | 633 | 10.21 | 18 |

**Parser result:** 516 frame records; 11,567 emission samples; 0 malformed records; 0 out-of-bounds sample coordinates; 0 frames above the 32-point limit.

The lower count for male Wand is the dataset's own recorded coverage (62 frames), not a validation failure. The source index lists the same counts.

## 4. Source identity — unresolved integration gate

Each TXT header contains a 12-hex-character `src=` prefix. EWW's `tools/verify.py` computes MD5 of the original game composite sheet and compares its first 12 hex characters to this header. That check is explicitly intended to detect a changed source sprite sheet.

The eight PNGs uploaded separately in this conversation are 1260×1540 RGBA diagnostic/contact-sheet images. They are not the original source composite sheets expected by EWW's verifier. Their file MD5 values do not establish the EWW `src=` identity.

The compact EWW mask PNGs have different dimensions (roughly 499–511 pixels wide and 72–320 pixels high), because they contain packed frame crops rather than the original 140×140-cell game sheet.

Therefore:
- TXT structure and internal coordinates are validated.
- The EWW dataset's declared source identity is preserved in each header.
- Exact correspondence to the current target APK's original composite sheets is **not yet verified**.
- Do not feed these coordinates into runtime until the original source composite PNGs are checked with EWW's 12-character MD5 procedure and the frame mapping is confirmed.

Required source assets for the next gate:
`data/sprites/composite/female_mainhand_greatstaff.png`, `female_mainhand_mace.png`, `female_mainhand_staff.png`, `female_mainhand_wand.png`, and the four male equivalents, from the exact game asset set used by the target APK.

## 5. Spirit integration design

Keep these data layers separate:

1. **WFXM:** existing authoritative runtime geometry; immutable.
2. **EWW semantic sidecar:** optional frame-local anchors and emission samples; additive only.
3. **Spirit Light Field runtime:** consumes validated semantic sidecar data when available, otherwise retains the existing WFXM-derived fallback.

Proposed logical fields:
- per-frame `tip`;
- per-frame `light`;
- per-frame emission sample array `(x,y,t,weight)`;
- source-sheet key and frame coordinate `(col,row)`;
- source MD5 prefix and format version.

Do not assume the runtime's current WFXM transformed-point array can be substituted for EWW points without an explicit coordinate conversion. EWW points are frame-local source coordinates; WFXM points are transformed mask coordinates after the existing flip handling. Avoid applying mirror transforms twice.

Family behavior should be derived from the validated semantic anchors and samples:
- Greatstaff: elongated field with headward emphasis;
- Staff: narrow shaft field with stronger working-end contribution;
- Mace: concentrated field around the head;
- Wand: compact tip-centered field.

These are profile intentions, not runtime-validated behavior. Do not introduce per-family hard-coded coordinates when the EWW frame data already supplies them.

## 6. Files and hashes

Target TXT files are retained in the uploaded archive under:
`WeaponFX_by_Eww/data/weaponfx/composite_<gender>_mainhand_<family>.txt`

Target PNGs are the corresponding compact EWW atlases. Do not confuse these with the user's 1260×1540 diagnostic PNGs or with original game composite sheets.

Archive SHA-256: `4487544901eca1f9a29906092f863f1b14efe41972a8b1157f987b52ee66ad04`.

## 7. Next actions

1. Obtain the eight original composite sprite sheets from the exact asset build.
2. Run EWW `tools/verify.py` (or reproduce its MD5-prefix check) against those source sheets.
3. Confirm `col,row` frame identity and compare anchors/samples against representative frames.
4. Only after passing the source gate, add EWW semantic sidecar files in a new directory. Never modify existing WFXM.
5. Implement a read-only Spirit sidecar loader with safe fallback to current WFXM behavior.
6. Validate Smali with Python: method descriptors, register bounds (especially v0–v15 for narrow formats), invoke word counts/ranges, labels, parameter/local mapping and ZIP CRC.
7. Do not claim APK build or device validation until actually performed.

## 8. Explicit non-claims

- No existing WFXM file was modified in this audit.
- No EWW sidecar was installed into the APK.
- No Smali runtime integration was made.
- No Apktool assembly, APK build, installation or device test was performed.
- Structural TXT validation does not prove that the EWW source sheets match the current APK assets.


## 9. Correction — original dialogue PNGs are available (2026-12-11)

The eight PNGs were already uploaded in the same conversation and are present in the active runtime. The previous cold-start wording that asked the user to upload the eight original sheets again was incorrect.

Files inspected:
- `female_mainhand_greatstaff.png` — 1260×1540 RGBA
- `female_mainhand_mace.png` — 1260×1540 RGBA
- `female_mainhand_staff.png` — 1260×1540 RGBA
- `female_mainhand_wand.png` — 1260×1540 RGBA
- `male_mainhand_greatstaff.png` — 1260×1540 RGBA
- `male_mainhand_mace.png` — 1260×1540 RGBA
- `male_mainhand_staff.png` — 1260×1540 RGBA
- `male_mainhand_wand.png` — 1260×1540 RGBA

All eight dimensions equal a 9×11 grid of 140×140 frames. These are the user's supplied weapon composite/contact sheets and must be treated as available source evidence, not as missing uploads.

Their current container SHA-256 values:
- female Greatstaff: `f410914b692b63c133251831621ef413d941830c279b49488ef57715c8480280`
- female Mace: `795f08442b3e323321671fc053035dc1a864e546799d60322c5976ad7f18a011`
- female Staff: `e52ab7ea1d0a0eeee120b5625924079bbc8f25c315619480be980e5fcef56ef1`
- female Wand: `942f82ae568824f06766319056beb400daced41636ab99e67f187bc05fafc168`
- male Greatstaff: `37aaf1846e6846287f39f18a4dc8c0e51ec64b4cb6aa17416ea2c0c900485802`
- male Mace: `b556311ec5c618c0bd4316e517378722515d8ea3ada41cef4d41df9e9d1d3e9f`
- male Staff: `85cdd4bd217ef91c115a6a4d20df9e2ae6f36b4095dd4a36feb09de7a0de7cf8`
- male Wand: `1b02ca545341fd5a12cca5476989a420cd68baff69c6e5683ba0279af6e02568`

The EWW `src=` values are MD5 prefixes of the exact source-file bytes, according to `tools/verify.py`. A mismatch against the uploaded container file's MD5 is not sufficient to conclude that the sheet is a different game version: image upload/normalization may change PNG encoding while retaining dimensions and pixels. Conversely, dimensions alone do not prove pixel identity.

**Correct next verification:** inspect the eight uploaded PNGs at the pixel level, compare their 140×140 frame geometry and alpha content against EWW frame records/mask PNGs, and determine whether the upload preserved the original decoded pixels. If an exact original byte stream is unavailable, record the MD5 gate as unprovable from the normalized upload rather than asking for the same files again. Proceed with visual/pixel correspondence checks, preserving all WFXM files unchanged.
