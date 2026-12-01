# Procedural Weapon FX — Cold Start
Date: 2026-12-01
Branch: weapon-enchantment-fx
Repository: lamrofen89-netizen/exiled-kingdoms-mod

## New direction
The user proposed replacing weak/static pre-authored flame strips with code-generated flame that analyzes weapon sprite pixels and uses the weapon's actual silhouette/color pixels as the spatial basis. This is a new research/implementation direction, not yet implemented.

Goal: build a procedural elemental FX system whose effects are geometrically related to the equipped weapon sprite, rather than a generic actor-centered overlay.

## Concept pipeline
1. Locate and extract weapon sprites/textures from the supplied graphics/assets archive.
2. Use Python for offline image analysis and prototyping:
   - inspect RGBA and alpha masks;
   - segment sprite silhouette from transparency/background;
   - analyze color clusters and palette/brightness;
   - identify likely blade/head/shaft/handle regions heuristically;
   - infer dominant weapon axis and candidate flame anchors;
   - generate debug masks, overlays, still frames, and GIF previews.
3. Validate heuristics against a representative sample: swords, daggers, axes, maces, bows, and mixed/colored weapons. Color alone must not be treated as semantic truth; combine alpha/silhouette, shape, dominant axis, and palette scoring.
4. Export compact metadata/masks or calibrated anchors suitable for Android runtime. Avoid requiring Python in-game.
5. Implement runtime simulation/rendering in Java where feasible, with minimal Smali hooks. Python remains the analysis/test/asset-preparation tool.
6. Start with Fire, then generalize the geometry/runtime to Cold, Shock, Toxic, etc.

## Proposed procedural fire model
- Flame field/anchors aligned to the weapon's blade or head region.
- Time-varying tongues: upward drift in the inferred local direction, turbulence, width/height variation, flicker, and color gradient.
- Hot core (white/yellow), mid flame (yellow/orange), outer flame (orange/red), plus sparks.
- Optional glow/light pass, carefully measured for draw-call and performance cost.
- Animation must continue while idle and not depend on running/attacking animation.
- Reconcile local weapon orientation with actor facing and attack pose. Exact weapon transforms are not currently exposed/verified.

## Architecture proposal
Python offline:
- Sprite inventory/extractor
- Sprite segmentation and color/shape analysis
- Weapon region/axis estimator
- Flame mask/anchor generator
- Debug visualizer and frame/GIF renderer
- Batch validation report

Android runtime (Java core; narrow Smali bridge):
- Weapon FX resolver/classification
- Per-weapon geometry/metadata lookup
- Procedural particle/flame simulation with deterministic seed and bounded allocations
- Renderer that respects Batch state and avoids per-frame allocations
- Settings gates and low-volume diagnostics
- Runtime lifecycle keyed to equipped weapon/actor, no leaked pooled effects

## Important constraints
- Preserve the known working v1.6.2 patch as baseline/rollback; do not overwrite it during experiments.
- v1.6.2 has user-confirmed build and visible Fire, but remains actor-relative, not accurately attached to the weapon.
- Python analysis must use real extracted sprites from the current supplied asset baseline, not fabricated examples.
- Do not claim accurate sprite recognition until debug overlays are reviewed on real assets.
- Do not claim Java-to-DEX, APK build, or game testing unless actually performed.
- Smali work: use Python for register/structure checks; prefer new helper classes and narrow hooks; verify signatures against the exact current baseline.
- Patch archives should contain only changed/new files, not the whole project.

## First research tranche
1. Find the exact current weapon sprite/texture assets and extraction format.
2. Build Python inventory and contact sheet for weapon sprites.
3. Select representative sprites and inspect alpha/palette/geometry.
4. Prototype segmentation and weapon-axis detection; create debug images.
5. Compare inferred flame anchors against actual character weapon rendering/facing. Actor/hand transform calibration is a separate required step.
6. Evaluate whether runtime can draw procedural geometry/particles using the game's LibGDX version and available Batch/Texture APIs; avoid committing to shaders prematurely.
7. Design performance-safe simulation: fixed/bounded particle counts, no allocations in render loop, update only when FX enabled and weapon equipped.

## Status at cold start
- Existing WeaponEnchantmentFX work through v1.6.2 is preserved and documented in parent COLD_START.md.
- The procedural pixel-analysis approach is approved as the next research direction.
- No procedural sprite analyzer, masks, Java simulation, runtime hooks, or game patch have been implemented yet.
- Next action: inspect and inventory real weapon sprite assets using Python, then create the first analyzer/debug visualizer.

## Stage 0 — supplied sprite archive inventory and first analyzer (2026-12-01)

User supplied `sprites.zip` (831 PNGs). Python inventory identified **193 composite weapon atlases** in `sprites/composite/*mainhand*` and `*offhand*`:
- 162 files: 1260×1540 RGBA
- 29 files: 560×700 RGBA
- 2 files: 1260×1540 LA

These are sparse character/weapon composite-animation atlas images, not isolated weapon crops. Whole-image alpha bounds therefore cannot be interpreted as a single weapon silhouette. We need identify frame layout and separate weapon pixels from body/hand pixels first. This also suggests the approach can later generalize to armor using atlas/frame analysis, but the first target remains weapon geometry.

Python Stage-0 work completed locally:
- extracted the 193 mainhand/offhand composite atlases;
- generated 9 contact-sheet pages;
- ran alpha-mask analysis on all 193 assets;
- emitted per-image JSON, aggregate JSON and CSV, including alpha occupancy, bounding boxes, row/column occupancy runs, and connected-component geometry;
- wrote the reusable analyzer `analyze_weapon_masks.py`.

Local package: `ProceduralWeaponFX_Stage0_SpriteAnalyzer.zip` (includes extracted user-provided sprites, contact sheets, analyzer and baseline analysis). **Do not commit the extracted sprites to GitHub**; the repo receives code and analysis metadata/report only.

Initial conclusion: alpha occupancy and connected components are useful for discovering frame bands and pixel clusters, but atlas segmentation is the next gate. Do not infer blade/head/shaft semantics or flame anchor accuracy yet. v1.6.2 remains untouched.

Next:
1. inspect atlas contact sheets and occupancy-run patterns to infer frame grid;
2. crop individual frames and create alpha-mask/contour previews;
3. test segmentation on sword, dagger, axe, mace, bow, and colored variants;
4. establish weapon-specific vs character/hand pixel separation;
5. only then estimate local axis and candidate FX anchor zones.


## Stage 1 — weapon/shadow separation direction (2026-12-01)

User clarified that blade vs handle classification is not a priority. The immediate segmentation objective is the complete weapon silhouette separated from its shadow and unrelated composite pixels. Treat weapon as one mask/object for now; defer semantic regions.

An experimental Python analyzer was added: `python/analyze_weapon_shadow.py`. It emits competing candidate masks from alpha, fixed luminance thresholds, chroma, and image-relative luminance quantiles. It also emits luminance-contrast and alpha diagnostics. Candidate masks are explicitly unvalidated; dark weapon materials can be lost by brightness rules and grayscale weapons can be lost by chroma rules. Visual review and frame-level comparisons are required before selecting a classifier.

Stage-1 sample review used dagger, crossbow, axe, hammer, staff, and wand atlases. It confirmed the atlas pixels are very sparse and the low-contrast previews obscure visual interpretation. No reliable weapon-vs-shadow classifier has yet been selected. Next priority is frame segmentation and enhanced diagnostics, then comparative masks across frames to isolate the stable weapon pixels from cast-shadow/background pixels.

The local sample diagnostics are in `procedural_weapon_fx_analysis/shadow_candidates_sample`; user asset pixels remain local and are not committed. v1.6.2 remains untouched.


## Stage 2 — atlas grid discovery and frame crops (2026-12-01)

Python inspection of six representative atlases found a strong, repeatable **140×140 cell grid hypothesis**:
- 1260×1540 atlases divide into 9 columns × 11 rows (99 frame cells; observed occupied counts 68–69 in the sample).
- 560×700 atlases divide into 4 columns × 5 rows (20 cells; the crossbow sample had all 20 occupied).
- The 140-pixel periodicity is supported by alpha occupancy projection bands and visual frame contact sheets. Treat it as empirically discovered for this archive, not as a guaranteed format for every future asset.

New reusable tool: `WeaponEnchantmentFX/python/analyze_weapon_atlas_grid.py`. It slices the atlas grid, records per-cell alpha occupancy/bounds and threshold counts, emits alpha>=64/128/192 masks, and creates per-atlas contact sheets. It does **not** label weapon vs shadow. Sample run matched 20 atlases because substring filters also selected related weapon variants; this is useful for batch inspection, not a full 193-atlas run.

Local outputs: `/mnt/data/pwfx_stage2/sample` and six representative grid sheets in `/mnt/data/pwfx_stage2/stage2_grid`. Source PNGs remain local and are not committed. Review showed individual weapon pixels are still small and low-contrast within cells; threshold masks alone cannot safely classify dark weapons. The next step is cross-frame registration/comparison within each animation atlas, evaluating high-alpha/high-contrast pixels against low-alpha shadow candidates and producing visual overlays for manual validation. No classifier is accepted yet. v1.6.2 remains untouched.


## Stage 3 — full-atlas component/color diagnostics (2026-12-01)

All 193 atlases were processed with `python/analyze_weapon_components.py`, using the empirical 140×140 grid. Batch results: 11,873 occupied frame cells; 33,246 connected components. Component metadata includes area, bbox, mean RGB/luminance, median luminance, alpha, near-black fraction and low-luminance fraction. RGB-boosted contact sheets make weapon pixels much easier to see.

A diagnostic pattern appeared in 8,695 frames (73.23%): at least one component with mean luminance <=8 and one component >8 (both area >=3). In many reviewed frames, the near-black component is spatially offset below/bracketing the brighter weapon and is a plausible shadow candidate. This is only a clue: black weapon materials can share the same features. No classifier/mask is accepted.

Added tool: `python/analyze_weapon_components.py`. Local package `ProceduralWeaponFX_Stage3_ComponentDiagnostics.zip` contains analyzer, aggregate JSON/CSV and six enhanced sample contact sheets; original sprites are not included. Detailed report: `STAGE3_COMPONENT_DIAGNOSTICS_2026-12-01.md`.

Next: component ID overlays; geometry/offset features; cross-frame temporal comparison; manually review false positives, especially dark weapons. v1.6.2 untouched, no runtime/Smali/Java changes.


## Stage 4 — connected-component overlay sheets (2026-12-01)

Added `python/make_weapon_component_overlays.py`, which boosts RGB and colors connected alpha components for manual inspection. Labels report atlas cell row/column and component count. Colors are arbitrary per-frame component IDs; they are not semantic weapon/shadow labels. Six sample sheets (dagger, crossbow, axe, hammer, staff, wand) were generated locally and packaged as `ProceduralWeaponFX_Stage4_ComponentOverlays.zip` without original sprites.

Visual review confirms that many frames contain spatially separated dark and brighter components, but components can merge/split and some frames have only one component. Component count alone is not a segmentation rule. Next: geometry and cross-frame positional consistency to score shadow candidates, followed by dark weapon false-positive review. No accepted classifier; v1.6.2 untouched.


## Stage 5 — exploratory pair geometry diagnostics (2026-12-01)

Added python/analyze_weapon_pair_geometry.py to rank plausible dark/brighter connected-component pairs using luminance contrast, candidate darkness, spatial proximity and area balance. The tool records component bboxes, centroids, pair gap and centroid offset. It does **not** classify weapon/shadow, and its scores are heuristic, not confidence.

Sample run on dagger, crossbow ranged, axe, hammer, greatstaff and wand: occupied frames = 68, 20, 69, 68, 69, 68 respectively; retained pair candidates = 127, 46, 137, 154, 158, 86. Mean best-pair scores = 85.9, 71.6, 78.7, 79.3, 71.5, 59.6. High scores are not proof: visual review showed tiny specks can score highly, dark weapon pixels may be mistaken for shadow, and connected components merge/split across frames.

Stage 5 report: STAGE5_GEOMETRY_DIAGNOSTICS_2026-12-01.md. Local package ProceduralWeaponFX_Stage5_GeometryDiagnostics.zip contains analyzer, per-atlas JSON/CSV and overlay sheets for six samples; no original sprite PNGs.

Next: improve manual review with zoomed frame crops, neutral-background alpha-mask visualization, top-pair alternatives, and temporal matching based on spatial/shape similarity (not component IDs). No accepted classifier. No Java/Smali/runtime changes; confirmed v1.6.2 untouched.


## Stage 6 — temporal component review (2026-12-01)

Added Python analyzer `python/stage6_temporal_review.py`. It computes component geometry/luminance descriptors and associates components between adjacent occupied atlas cells using centroid, area, aspect ratio and luminance cost with Hungarian assignment. It also ranks dark/bright pair hypotheses and generates tightly cropped magnified review sheets: neutral composite, alpha mask, RGB-enhanced composite, candidate overlay. This is diagnostic only; row-major occupied-cell order is a working hypothesis, not verified animation sequencing. Component tracks are not semantic weapon/shadow labels, and pair score is not confidence.

Six-atlas sample: dagger 68 cells/14 tracks/34 sheets; crossbow ranged 20/17/10; axe 69/20/35; hammer 68/16/34; greatstaff 69/35/35; wand 68/12/34. The tiny sparse pixel regions inside 140x140 cells require tight crop and nearest-neighbor magnification. Candidate pairs still include small specks; no classifier accepted.

Report: `STAGE6_TEMPORAL_REVIEW_2026-12-01.md`. ZIP `ProceduralWeaponFX_Stage6_TemporalReview.zip` (190 entries, CRC PASS, ~5.7 MB) contains analyzer, descriptors, and review sheets for six samples; original sprites are excluded. Next: manual review and better mask/temporal feature analysis before expanding to all atlases. No Java/Smali/runtime changes; v1.6.2 untouched.


## Stage 7 — alpha distribution diagnostics (2026-12-01)

Full batch across 193 mainhand/offhand atlases and 11,873 occupied cells: 1,774,439 nonzero-alpha pixels. Distribution: alpha 1–63 706,956 (39.84%); 64–127 344,965 (19.44%); 128–191 283,841 (16.00%); 192–255 438,677 (24.72%). Median per-frame low-alpha share is 40.60%; median alpha>=128 share 37.96%; p90 low-alpha share 61.82%.

This confirms alpha is broadly distributed; it does not prove low alpha is shadow. Low alpha may be shadow, anti-aliasing or translucent weapon material, and high-alpha pixels may also be non-weapon composite content. No alpha-threshold silhouette accepted.

Tool `python/analyze_weapon_alpha_distribution.py`; report `STAGE7_ALPHA_DISTRIBUTION_2026-12-01.md`; package `ProceduralWeaponFX_Stage7_AlphaDistribution.zip` (4 entries, CRC PASS, ~186 KB) includes analyzer, frame-level CSV, summary JSON, README; no sprites. Next: visually compare alpha-threshold masks in tightly cropped frames and test mask stability/offset consistency. No runtime/Java/Smali changes; v1.6.2 untouched.


## Stage 8 — alpha-threshold mask comparison (2026-12-01)

Full batch across 193 mainhand/offhand atlases and 11,873 occupied cells; compared alpha thresholds 1, 32, 64, 96, 128, 192. Median frame mask pixels/bbox/components: alpha>=1 136/25×31/3; >=32 96/23×29/3; >=64 77/22×29/4; >=96 62/20×28/5; >=128 49/19×26/5; >=192 28/13×14/4. Median adjacent-mask IoU: 1↔32 0.722; 32↔64 0.823; 64↔96 0.813; 96↔128 0.804; 128↔192 0.574.

Thresholding reduces mask area/bbox; the biggest stability drop is 128→192. Component count is non-monotonic because thresholding can split faint bridges and then remove fragments. Similarity/stability does not imply semantic weapon/shadow correctness. Alpha-only separation remains rejected. Visual comparison panel covers dagger, crossbow, axe, hammer, greatstaff, wand (first occupied frame per sample only). Tool `python/stage8_alpha_thresholds.py`; report `STAGE8_ALPHA_THRESHOLD_REVIEW_2026-12-01.md`; ZIP `ProceduralWeaponFX_Stage8_AlphaThresholdReview.zip` includes analyzer, CSV, summary JSON, visual panel and report, no original sprites. Next: temporal persistence and spatial-offset consistency; no runtime/Java/Smali changes, v1.6.2 untouched.


## Stage 9 — temporal persistence and pair-offset diagnostics (2026-12-01)
- Python diagnostic across 193 weapon atlases / 11,873 occupied cells. Components alpha>0, area>=3 tracked by Hungarian matching on centroid/area/aspect/luminance; tracks are heuristic, not semantic.
- Per-frame dark/bright candidate pairs require component area>=4, bbox gap<=70 px, luminance contrast>=8. Independent frame ranking (not track-identity-aware) gives 192/193 atlases with ≥3 candidate frames; median 61 pair frames/atlas.
- Median tracks persisting ≥3 cells: 14; median dark-luminance tracks (<30 mean luminance) persisting ≥3: 7. Median offset-consistency ratio 0.913; mainhand 0.891, offhand 0.956. Median vector approximately (-7,-15) px (bright minus dark centroid).
- This repeated displacement is only a hypothesis generator: independent pair selection, atlas/crop conventions, merges/splits, and false candidate associations can produce misleading stability. Crossbow-like atlases are outliers (~0.27 consistency, positive displacement). No shadow classifier accepted.
- Report `STAGE9_TEMPORAL_OFFSET_REVIEW_2026-12-01.md`; ZIP `ProceduralWeaponFX_Stage9_TemporalOffsetReview.zip` contains analyzer, per-atlas/frame CSV, summary JSON, sample panel, report; no original sprites.
- Next: track-aware validation of dark/bright candidate pairs and review outliers. No runtime/Java/Smali changes; v1.6.2 untouched.


## Stage 10 — track-aware pair validation (2026-12-01)
- Full batch: 193 atlases / 11,873 occupied cells. Hungarian component tracks; per-frame dark/bright candidate pairs ranked independently, recurrence then measured by track-pair IDs.
- 192/193 atlases contain recurring selected track-pair candidates. Summary top-3 pair records per atlas: 521 recur ≥4 frames; median recurrence 8 frames. Median recurring track-pair count/atlas: 9.
- Example female mainhand dagger tracks 3:1 recur 36 frames; median offset (-6.33,-14.74), gap 8.60 px, dark mean luminance 0, bright 78.7. Buckler pair examples recur 41 (female) / 29 (male) frames, offsets around (-7,-16).
- Recurrence/offset consistency is stronger than Stage 9 independent-frame metrics but still heuristic: track association may fail at merges/splits; atlas row-major chronology is unverified; dark pixels may be shadow, weapon material, outline or other content. No accepted classifier.
- Report/package: `STAGE10_TRACK_PAIR_VALIDATION_2026-12-01.md`, `ProceduralWeaponFX_Stage10_TrackPairValidation.zip`; no sprite source files.
- Next: manually review persistent pair overlays/outliers and test candidate dark-track subtraction against weapon silhouette. Runtime/Java/Smali unchanged; v1.6.2 untouched.


## Stage 11 — visual track-pair review (2026-12-01)
- Reviewed four selected cells each from six recurring track-pair examples: female dagger, female/male bucklers, female axe, male hammer, female crossbow.
- Visual sheets show dark (blue) and bright (red) candidate tracks alongside tight composite crop and diagnostic dark-track subtraction.
- In several samples, candidate tracks do not align with the apparent weapon pixels; subtracting dark candidate leaves the apparent weapon unchanged. Recurrence/offset metrics therefore do not establish shadow identity. Crossbow remains an outlier with short recurrence and different geometry.
- Stage 11 blocks current track-pair-to-shadow classifier. Keep tracking diagnostic-only; future candidate scoring needs a weapon-object/silhouette anchor and visual alignment. Report/package `STAGE11_VISUAL_TRACK_REVIEW_2026-12-01.md`, `ProceduralWeaponFX_Stage11_VisualTrackReview.zip` (no source sprites). No runtime/Java/Smali changes; v1.6.2 untouched.


## Stage 11 correction and Stage 12 track diagnostics (2026-12-01)
- Correction: initial tight-crop Stage 11 presentation was misleading; corrected full-frame masks/boxes are coordinate-consistent. The dagger sample confirms selected recurring dark/bright pair components are separate from apparent weapon pixels; removing dark candidate leaves weapon pixels. Do not generalize; pair recurrence alone is not semantic shadow evidence. Corrected report/package: `STAGE11_CORRECTED_REVIEW_2026-12-01.md`, `ProceduralWeaponFX_Stage11_CorrectedReview.zip`. Earlier Stage 11 interpretation superseded.
- Stage 12 batch: 193 atlases / 11,873 occupied cells. Exploratory track ranking by persistence, area, luminance, aspect. Top-ranked-track median persistence 0.5797 (p90 0.90; min 0.1884), median area 68 px (p90 119), median luminance 48.25 (range 0–137.8). These are not weapon classifications; dark and similarly persistent tracks exist.
- Stage 12 report/package: `STAGE12_TRACK_OBJECT_CANDIDATES_2026-12-01.md`, `ProceduralWeaponFX_Stage12_TrackCandidates.zip`. Next: develop silhouette/axis/shape cues and validated temporal matching. Runtime/Java/Smali unchanged; v1.6.2 untouched.


## Stage 13 — Weapon-Object Shape Diagnostics (2026-12-01)
- Offline batch: 193 atlases / 11,873 occupied cells / 4,664 component tracks. Added exploratory descriptors: PCA elongation/axis, convex-hull pixel solidity, contour perimeter/compactness, bbox aspect, area, luminance, persistence. Top-track per-atlas stats: median persistence 0.1594 (p90 0.5319, max 1.0); area median 46.5 px (p90 101); elongation median 3.512 (p90 7.51); solidity median 1.0 (degenerate tiny components may trivially score 1); compactness median 0.406 (p90 1.407, raster/scale-sensitive); bbox aspect median 1.0075; luminance median 20.62.
- Visual review of six canonical atlases and tight crops shows highest-ranked tracks can be tiny/sparse/disappearing, so no object track classifier accepted. Temporal IDs may split/merge/drift; frame chronology unverified.
- Package/report: `STAGE13_SHAPE_ANALYSIS_2026-12-01.md`, `ProceduralWeaponFX_Stage13_ShapeDiagnostics.zip`. No source sprite atlases in package. Next: manual object anchors and validated mask/temporal correspondence. Runtime/Java/Smali unchanged; v1.6.2 untouched.


## Stage 14 — Manual Anchor Track Validation (2026-12-01)
- Six manually selected local candidate tracks highlighted blue in visual review: female dagger track 1 (45/69, persistence .6522, median area 18, luma 75.66); female buckler track 3 (69/69, 1.0, area 47, luma 52.43); male buckler track 1 (61/69, .8841, area 78, luma 57.04); female axe track 2 (48/69, .6957, area 66.5, luma 44.24); male hammer track 1 (29/68, .4265, area 42, luma 45.55); female crossbow track 5 (18/20, .9, area 88, luma 106.72). Track IDs are local matcher IDs, not semantic IDs.
- Nearest dark-component offsets (luma <=5, area>=3): dagger median dx +6.124, dy +14.373 (45 pairs); female buckler +5.593,+14.825 (66); male buckler +6.691,+16.295 (60); axe +5.851,+14.640 (46); hammer +4.330,+13.798 (29). Crossbow only 5 pairs and weak/outlier geometry.
- Similar below/right offsets in four categories are exploratory; nearest-dark selection can be unrelated, track drift/splits possible, and atlas row-major chronology is unvalidated. No classifier/subtraction accepted. Report/package: `STAGE14_MANUAL_ANCHOR_TRACK_VALIDATION_2026-12-01.md`, `ProceduralWeaponFX_Stage14_ManualAnchorValidation.zip`. Runtime/Java/Smali unchanged; v1.6.2 untouched. Next: object-relative mask alignment/shape validation on anchor-selected pairs, with manual visual truth.


## Stage 15 — Object-Relative Offset Validation (2026-12-01)
- Stage 14 nearest-dark centroid offsets normalized by manually selected anchor bbox width/height/diagonal. Six sample results: median normalized distance axe .7579 (46 frames), crossbow .4097 (5 only), dagger 1.5019 (45), female buckler 1.0120 (66), hammer 1.0923 (29), male buckler .9995 (60). IQRs are variable; no universal offset.
- Dagger's tiny anchor magnifies normalized values; anchor quality is critical. Crossbow sample too sparse. Visual sheets show green anchor, dark candidate box, centroid vector; nearest-dark may be unrelated, tracks drift/split, atlas chronology unverified.
- Report/package: `STAGE15_OBJECT_RELATIVE_VALIDATION_2026-12-01.md`, `ProceduralWeaponFX_Stage15_ObjectRelativeValidation.zip`. Conclusion: no universal object-relative shadow offset, no classifier/subtraction accepted. Next: larger object mask/silhouette anchors, validate against visible weapon geometry. Runtime/Java/Smali unchanged; v1.6.2 untouched.


## Stage 16 — Procedural Flame Texture / In-Game Test (2026-12-01)
User approved testing procedural generation in-game while postponing shadow separation. We are deliberately testing the generated effect shape as-is: flame motion, flicker, color, glow, and how the existing actor-relative v1.6.2 overlay renders it.

Verified native strip mapping from existing Smali audit: GameAssets.s index 12 = fire_small; index 14 = fire_medium. EffectAnimation loads 12 frames from 140×140 strip cells and loops at 0.1 s/frame. v1.6.2 already uses those two strips for core and glow, so a texture-only replacement can test procedural output without runtime code changes.

Generator v3 is committed as `procedural_flame_generator_v3.py`; Stage16 report: `STAGE16_IN_GAME_PROCEDURAL_FLAME_TEST_2026-12-01.md`. It produces 1680×140 RGBA strips for fire_small and fire_medium using multiscale noise, center drift, edge turbulence, rising tongues, heat gradient/core, and a low-alpha glow. v1/v2 visual prototypes are preserved locally; v3 is the in-game test candidate.

Experimental package: `ProceduralWeaponFX_Stage16_InGameFlameTest_v3.zip`. Replaces only `assets/data/sprites/effects/fire_small.png` and `fire_medium.png`, and includes generator, contact sheets, GIFs, README. ZIP CRC PASS; dimensions and 12 frames verified; SHA-256 `786c3fdcc33d5a5e735afd98ad98afb6fb3d8310b4fa2c25019d0491017627a1`. This is a global texture replacement and may alter other native uses of these effects.

No APK build/install/in-game test was performed here. No Java/Smali/runtime changes; v1.6.2 remains unchanged. Shadow separation, silhouette recognition, and weapon-specific geometry are deferred. Next: user tests texture patch with v1.6.2, then tune flame shape, movement, alpha, color/core, and glow from in-game feedback before resuming mask analysis.

### v4 iteration (current test package)
v3 visual review exposed excessive background alpha. v4 gates noise to flame geometry, compacts the flame body, and strengthens soft glow modestly. v4 is the preferred user test package; v3 is retained as earlier iteration. Package `ProceduralWeaponFX_Stage16_InGameFlameTest_v4.zip`, CRC PASS, both strips 1680×140 RGBA / 12 cells. SHA-256 `da29e82deeaead2731de70b55e3242a66b8e3051b4afbce9bcaa5f950a21790e`. Report and source generator v4 are committed.

## Stage 16 — v4 Asset Integration Patch Prepared (2026-12-01)
Prepared texture-only package `WeaponEnchantmentFX_ProceduralFire_v4_AssetIntegration_patch.zip` containing replacement native strips `fire_small.png` and `fire_medium.png` at their exact asset paths. CRC PASS, both RGBA 1680×140 / 12 frames. Package SHA-256 `5502233e64543412849b7cc640e0a3fa7a9710a7d0041190576b76ebf47800bb`. Requires the existing v1.6.2 runtime and v1.5 Character hook/settings. Global texture replacement may affect other native uses. No Java/Smali changed; no APK/game test performed. Report: `STAGE16_PROCEDURAL_FIRE_V4_INTEGRATION_PATCH_2026-12-01.md`. Next: user install/runtime feedback, tune visuals.


## Stage 17 — Mask-Driven Weapon Fire Prototype (2026-12-01)

**Important correction:** do NOT install the Stage16 native fire texture-replacement integration patch for this weapon-fire goal. It globally replaces native fire textures and does not make weapon sprites burn. Keep `fire_small`/`fire_medium` unchanged. The Stage16 replacement patch is discarded for this task.

Stage17 prototype added: `WeaponEnchantmentFX/weapon_fire_mask_generator_stage17.py`. It accepts a weapon RGBA sprite or mask and produces a separate 12-frame RGBA fire overlay, GIF preview, and extracted mask. Synthetic sample only; not an actual EK weapon. The visual proof shows attached screen-up flame tongues but remains stylized/rough. No shadow separation, weapon-axis orientation, runtime hook, Smali/Java changes, APK build, install, or game test.

Local package: `ProceduralWeaponFX_Stage17_MaskDrivenPrototype.zip`, SHA-256 `41302a044b5b3b4129aa24a01401405195fe75762dfa24f2e7e8e15b5e0fdb85`, ZIP CRC PASS. Report: `STAGE17_MASK_DRIVEN_FIRE_PROTOTYPE_2026-12-01.md`.

Next: use a real extracted weapon frame; verify or manually correct weapon-only mask; generate overlay and review on original sprite; tune tongues/halo/core; only then design runtime overlay hook. Native fire assets remain untouched.


## Stage 17B — Real weapon sprite fire proof (2026-12-01)

Stage17B supersedes the synthetic-only visual test with a real frame from the provided `sprites.zip`: `sprites/composite/female_mainhand_axe.png`, row 2 / col 3 (140x140). Mask used alpha threshold 8 and largest connected component (77 pixels, bbox x=76..101, y=101..106). Other disconnected components were excluded in this controlled sample, not universally classified.

Added `weapon_fire_mask_generator_stage17_v2.py`: alpha-only mask extraction, largest-component/keep-components option, wider flame envelope, tapered tongues and separate glow. Generated 12-frame overlay strip/GIF and zoomed composited preview. Flame is visibly attached and flickers, but is stylized and screen-up, not weapon-axis aware. No runtime, Smali/Java, APK build/install/game test.

Package: `ProceduralWeaponFX_Stage17B_RealWeaponFireTest.zip`, ZIP CRC PASS, SHA-256 `f9018f065a5819917a83f4dd6afa72bf3e25bf3a6ee6d4f15f3c0edf7c073284`. Report: `STAGE17B_REAL_WEAPON_FIRE_TEST_2026-12-01.md`.

Next: test multiple actual weapons/frames; develop weapon-axis orientation and more robust mask selection; then review overlay behavior in runtime. Stage16 native fire replacement patch remains NOT to be installed for this goal.


## Stage 18 — multi-type real weapon mask test (2026-12-01)

- Tested eight actual atlas samples: dagger, hammer, greatstaff, longsword, crossbow, maul, wand, battleaxe. Selected cells by highest alpha>8 pixel count; this is diagnostic only and does not prove chronology.
- v2 diffuse pink/purple halo was judged too broad. v3 reduced glow/dilation and sampling, warmed the palette, and retained screen-up tongues.
- v3 is visibly more localized; still not runtime-ready. Sparse dagger/wand masks and disconnected atlas fragments expose mask-selection limitations. No universal shadow/component classifier is established.
- Generator: `WeaponEnchantmentFX/fire_generator_stage18_v3.py`; report: `WeaponEnchantmentFX/STAGE18_REAL_WEAPON_MULTI_TYPE_TEST_2026-12-01.md`; README: `WeaponEnchantmentFX/README_STAGE18.md`.
- Native `fire_small.png`/`fire_medium.png` remain unchanged. No Java/Smali/runtime hook, APK build/install, or in-game test.
- Local diagnostic package: `ProceduralWeaponFX_Stage18_MultiTypeTest.zip`; CRC PASS; SHA-256 `cedc9170d829f1268daf4d41de74771ee236e50d473a0a3d5b4d0f0bdc1e54b8`.

Next: improve mask selection and inspect component-preserving masks on more weapon orientations, then prototype axis/pose-aware direction. Do not integrate runtime yet.


## Stage 19 — component-mask/PCA audit (2026-12-01)

- Audited 759 occupied cells across 12 weapon atlases with alpha threshold >8. Largest connected component had median 54.3% of alpha pixels (quartiles 48.3%–64.7%), meaning largest-only frequently drops disconnected sprite parts.
- Controlled comparisons on dagger, greatstaff, crossbow, battleaxe suggest min component size 3 pixels preserves meaningful separated pieces better than largest-only for these samples; it is only a heuristic, not a universal classifier.
- Added `weapon_fire_mask_generator_stage19_v4.py`: min-component filtering, largest-only comparison mode, PCA axis/elongation diagnostics, and optional anchor spread along PCA axis. Flame tongues still rise screen-up; axis is not used as flame direction.
- Report and README added. Local package `ProceduralWeaponFX_Stage19_ComponentAxisAudit.zip`: CRC PASS, 30 entries, SHA-256 `72e5f120e7ea5aecb227ef3fed1145fc442cbbf2782c965757cf23c8c1c40c8e`.
- No Java/Smali/runtime hooks, APK build/install, or in-game test. Native `fire_small.png`/`fire_medium.png` unchanged.

Next: review component masks across more frames; assess temporal PCA stability; only then consider compact runtime metadata.


## Procedural Weapon FX — Stage20 temporal-mask audit (2026-12-01)
- Four atlases (dagger, greatstaff, crossbow, battleaxe) audited using alpha threshold >8 and min-component size 3.
- Occupied cells traversed row-major **provisionally; animation chronology is not verified**.
- Adjacent-mask overlap is low (median IoU: dagger 0.000, staff 0.099, crossbow 0.139, battleaxe 0.062). PCA orientation can swing widely; do not use PCA as universal flame direction.
- Direction remains screen-up. PCA is diagnostic or cautiously useful for anchor spread only. Re-extract per-frame alpha masks; keep component filter configurable, avoid largest-only universal mode.
- No Java/Smali hooks, APK build/install, or runtime test. Native fire textures remain unchanged.
- Stage20 ZIP: `ProceduralWeaponFX_Stage20_TemporalMaskStabilityAudit.zip`; SHA-256 `5082bf30b17fde505fe99a9445dab486ddd4f6a1d90514a33cba2cd40eac14d0`.
- Next gate: verify animation frame chronology from metadata/runtime capture, then rerun temporal stability before any runtime overlay prototype.


## Procedural Weapon FX — Stage21 composite-grid correspondence (2026-12-01)
- Audited 402 PNGs under `sprites/composite/` in `sprites.zip`, using alpha occupancy per 140×140 cell.
- 281 composites use standard 11×9 layout; 257 exactly match the actor atlas occupied-cell pattern (69 cells). 23 standard-grid composites have 68 occupied cells, one has 71 and differs. 118 use 5×4/20-cell grids; 2 slash assets use 5×5/15 cells; one anomalous file is 1460×1540.
- Standard mainhand sprites commonly share occupied-slot layout with actor atlases; ranged composites commonly use 5×4 grids. This supports slot correspondence but does not prove chronology, runtime current frame, draw transform, or render order.
- Stage21 package: `ProceduralWeaponFX_Stage21_CompositeGridAudit.zip`; SHA-256 `e7535e26213f8d4a5365db94c05acd7991eded08537eee5e74f4af9644500d33`.
- No Smali baseline archive was present in Stage21 workspace. Do not invent signatures. Next: inspect actual actor and weapon rendering/frame-selection code from current Smali baseline or runtime capture, then define narrow Java overlay hook. No runtime patch/build/install/test.


## Procedural Weapon FX — Stage22 all-slot preview (2026-12-01)
- Applied Stage19 v4 generator to all occupied slots in female dagger (69), female greatstaff (69), female crossbow (20), male battleaxe (69) composite atlases.
- Threshold alpha >8; min component 3; PCA axis spreads anchors only; flames screen-up.
- Mask retained-pixel medians/min/max: dagger 30/11/44; staff 252/69/390; crossbow 163.5/75/254; battleaxe 143/6/261. No empty masks in selected samples.
- Dagger's sparse silhouette yields small flames; next tune weapon-scale-aware intensity/anchor strategy without RGB fallback. Broad generator coverage is demonstrated, but runtime attachment is not.
- Package: `ProceduralWeaponFX_Stage22_AllSlotFirePreview.zip`; SHA-256 `b3fdb9e5eadd82db222053e67424d25251362abdd578625bff556ab6add46fe5`.
- Runtime frame index/chronology, draw coordinates, and actor-to-weapon transform remain unknown; current Smali archive was not available. No Java/Smali hook, APK build/install, or game test.


## Procedural Weapon FX — Stage23 adaptive flame scale (2026-12-01)
- Tested mask-area adaptive parameters against Stage22 fixed flame settings across 227 occupied cells: dagger 69, staff 69, crossbow 20, battleaxe 69.
- Formula candidate: height clamp(8+1.25√A,8,30); spread clamp(1+0.35√A,2,8); intensity clamp(0.72+0.18√(A/250),0.72,0.90), where A is retained alpha mask pixels (>8 threshold, component min 3).
- Area min/median/max: dagger 11/30/44; staff 69/252/390; crossbow 75/167/254; battleaxe 6/143/261.
- Adaptive effect scales down sparse dagger/small poses and up for large masks. Candidate only: dagger may become too small; large staff/axe can be dense. Need semantic-region tuning, no acceptance yet.
- Package: `ProceduralWeaponFX_Stage23_AdaptiveFireScale.zip`; SHA-256 `13781759f4cb6551dc7d52384eda29dee4450e7f94d43c0f161790b855af8e2c`.
- Offline only; no runtime chronology/frame index/draw transform, Java/Smali hook, APK build/install, or in-game test. Native textures unchanged.


## Stage26 — rendered anchor comparison (2026-12-01)
- Compared four real-weapon anchor strategies across 224 cells: Uniform, Broad-zone, Endpoint, Hybrid. Alpha-only mask threshold >8, components <3 pixels removed; Stage23 adaptive scale retained.
- Mean per-cell overlay alpha/pixels alpha>8: Uniform 37,268 / 592; Broad 31,552 / 521; Endpoint 32,103 / 528; Hybrid 36,941 / 589. Density proxies only, not perceived quality.
- Visual result: no universal winner. Dagger masks too sparse for robust differences; Broad may omit tiny parts. Staff broad-zone focuses wide areas but can miss narrow portions. Crossbow/battleaxe vary by pose. Uniform baseline; Hybrid candidate only.
- Stage26 ZIP CRC PASS; SHA-256 `76ab354966873147e3a037aa6a059be32251033771aed435e3f71e3e9b5a58e1`.
- No runtime/Java/Smali/APK/in-game changes or tests. Next: test lower-density hybrid ratios and sparse-mask glow-only fallback.


## Stage27 — hybrid density and sparse glow (2026-12-01)
- Tested uniform anchor density 8% vs 12%, Hybrid broad-zone ratio 50/65/80, and sparse glow-only on 224 cells.
- Mean alpha sum / pixels alpha>8: U8 31,354/520; U12 37,268/592; H50 36,696/586; H65 36,941/589; H80 35,926/574; glow-only 10,071/302.
- U8 reduces density ~16%; H50/H65 almost identical; H80 modestly lowers density. Glow-only too weak as standalone fallback at current settings, possible underlay only. No strategy accepted.
- ZIP CRC PASS; SHA-256 `d8caa5e88022f35b15f19019423b00e3446e84c762bc1fbc0e4377bef50097db`.
- No runtime/Java/Smali/APK/in-game changes or tests. Next: tune flame amplitude and minimum anchors for sparse masks.


## Stage28 amplitude/minimum-anchor sweep (2026-12-01)
- Corrected 140px grid slicing (9x11 standard atlases; 4x5 crossbow); 227 cells/2,043 variants. Stage27 declared reversed dimensions, so no strict cross-stage numeric comparison.
- Amplitude means: 0.75 = 28,989 alpha / 596 pixels>8; 1.00 = 38,805 / 612; 1.25 = 48,600 / 644.
- Minimum anchors 3/5/8: 38,347/611; 38,730/616; 39,316/625. Floor increase modest (~2.5% alpha), no high floor accepted globally.
- Review dagger/crossbow next; no runtime/Java/Smali/APK/game changes. Report: STAGE28_AMPLITUDE_MIN_ANCHORS_2026-12-01.md; ZIP CRC PASS, SHA-256 61d55fb705ccc1088567de06bbe5e084149c948131f8baba87bb957d06b431b1.

### Stage28 per-weapon note
Minimum-anchor floor mainly changes dagger: at amplitude 1.0, floor 3/5/8 produces 5,712/113; 6,974/131; 8,840/158 (alpha sum/pixels>8). Battleaxe/crossbow/staff metrics are nearly unchanged. Dagger still looks sparse; anchor floor alone is not a solution.


## Stage29 small-weapon model
69 dagger cells, 25 variants, 1,725 renders. Anchor floors 5/8/12/16, height x1.25/1.5/1.75, glow x1/1.5. Baseline 5,712 alpha/113 pixels>8; strongest 18,562/321 (+225%/+183%), density metrics only. Visual output still narrow strokes/glow rather than convincing flames; no winner. Stage30 should redesign flame geometry/taper/curvature. Candidate min8–12, height1.5–1.75, glow1–1.5. Full source `stage29_small_weapon_model.py`; report and cold start in repo. ZIP CRC PASS, SHA-256 9ddc41fc03536bf4148de98dbdc9fa0ef789d49455d80aeb8edb21fe305b266. No runtime integration.
