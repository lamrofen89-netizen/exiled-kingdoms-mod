# Stage 17B — Real Sprite Flame Test (2026-12-01)

## Source
A real frame was extracted from the provided `sprites.zip`, atlas `sprites/composite/female_mainhand_axe.png`, cell row 2 / column 3 (140×140). Raw frame preserved with transparency.

## Mask
Alpha threshold 8 and largest connected component. Selected component: 77 pixels, bbox x=76..101, y=101..106. Other disconnected components were excluded in this controlled test. This is a conservative test mask, not a universal classifier.

## Generator v2
`weapon_fire_mask_generator_stage17_v2.py`:
- Alpha-only input (no automatic opaque-background fallback).
- Largest-component selection with explicit keep-components option.
- Broader attachment envelope, softer glow, more visible tapered tongues.
- Separate overlay strip and GIF plus composite zoom GIF/contact sheet.

## Visual result
Flame attaches to selected weapon component and flickers over 12 frames. Still stylized. Weapon pixels are small in source frame and flame is screen-up rather than weapon-axis aligned. The lower dark component visible in the original remains in base sprite but is not used as fire mask.

## No game integration
No Java/Smali changes, runtime hook, APK build, install, or in-game test.

## Next
Test several real weapon frames and orientations; improve axis-aware flame direction and mask extraction; evaluate scale/alpha and sprite compositing in-game.
