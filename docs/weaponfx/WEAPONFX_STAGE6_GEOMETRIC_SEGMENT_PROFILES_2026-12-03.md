# WeaponFX Stage 6 — geometric segment profiles (2026-12-03)

## Goal
Move from one full-weapon mask to normalized segment masks, so the renderer can assign separate effect strength and particle behavior to blade, grip, shaft and weapon head.

## Source and method
- Reused the verified composite assets and Stage 2 core masks.
- Selected the same representative frame poses used in Stage 5.
- Each profile uses a manually oriented grip-to-tip axis informed by the mask's PCA major axis.
- Each segment is a normalized interval along that axis. Pixels are always intersected with the source core mask; empty regions are not filled.
- Coordinates are in the 140×140 composite-frame space, origin at top-left.

## Provisional profiles
| Weapon | Segments | Frame index |
|---|---|---:|
| Longsword | grip 0.00–0.20; blade 0.20–1.00 | 18 |
| Zweihander | grip 0.00–0.16; blade 0.16–1.00 | 18 |
| Axe | shaft 0.00–0.78; head 0.78–1.00 | 18 |
| Staff | shaft 0.00–0.72; head 0.72–1.00 | 56 |
| Hammer | shaft 0.00–0.78; head 0.78–1.00 | 9 |
| Dagger | grip 0.00–0.22; blade 0.22–1.00 | 25 |

The CSV includes endpoint coordinates, axis length, segment pixel counts and the provisional status of each measurement.

## Implications for effects
- Blade: directional glow and short travelling sparks.
- Grip: lower intensity or no effect.
- Axe/hammer head and staff head: separate bright emitter zone.
- Shock: brief arcs along blade/shaft, with a stronger head burst.
- Fire: restrained blade core plus local head particles.

## Limitations
1. Profiles cover one selected pose per weapon, not all animation frames.
2. Grip-to-tip orientation and segment intervals are provisional manual annotations, not game-authored sockets.
3. Dagger's core mask contains only 24 pixels and is especially sensitive to pixel-level changes.
4. This dataset contains no world/screen transform or runtime attachment API.
5. No Smali/Java changes, APK build, or device tests were performed.

## Artifacts
Local bundle: `WEAPONFX_Stage6_Geometric_Segment_Profiles.zip`.
SHA-256: `87785f2536ed31bb729fce2b34dd608ce897c0d54ecd328ca45d1715b0370a04`.

Contents: profile CSV/JSON, contact sheet, individual segment masks, and this report.

## Next concrete action
Trace how the game selects and positions composite weapon frames during animation. Establish whether the runtime exposes a stable sprite transform/weapon draw origin. Then validate segment endpoints across multiple frames before designing a runtime profile format. Keep the current masks offline until that transform contract is proven.
