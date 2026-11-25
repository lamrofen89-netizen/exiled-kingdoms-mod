

## Follow-up audit: current camera state identities (ConversationWindow and WorldMapImage) (2026-11-25)

### Current renderer's special conversation camera is identified

The previously obfuscated HUD boolean `Le/a/d/y;->M()Ljava/lang/Boolean;` is directly verified to return whether static `Le/a/d/y;->j0:Le/a/d/p;` is visible. Class `Le/a/d/p;` is `ConversationWindow.java`.

In the current renderer's camera-target branch:
- When `M()` is true, target coordinates come from the ConversationWindow's coordinates, rather than the Player.
- The conversation-specific camera offset/zoom branch is active; zoom approaches **0.75**.
- This is a confirmed scripted camera state and should suspend any ordinary user zoom override.

### Current HUD camera/UI mode values

HUD method `p()I` returns its internal mode field `a`. Mode transitions are controlled by HUD `c(I)V` and toggle method `f()V`:
- **Mode 0:** ordinary gameplay camera-follow path.
- **Mode 1:** overview/automap branch; renderer sets zoom from map width divided by 12 and pauses GameLevel.
- **Mode 2:** renderer skips the main camera-follow branch. Screen touch-drag forwards coordinates to HUD `a(FF)`, which moves the `WorldMapImage` actor (`Le/a/d/r1;`, source `WorldMapImage.java`) on screen. This is a UI-map reposition mode, not a verified free-camera mode.

The mode-2 mapping is source-supported by touch handler call sites and the HUD actor class. The internal user-facing label of the mode remains unverified.

### MobIntro equivalent in current archive

A full Smali string/reference scan of the current archive found no `MobIntro`, `focusId`, or `introZoom` identifiers. This does not prove the game has no scripted actor focus, but the Hybrid MobIntro mechanism cannot be mapped directly by name. Current direct source evidence confirms ConversationWindow focus and normal Player follow; any additional scripted focus states remain open.

### Revised current camera state matrix

| Current state | Direct source evidence | User zoom policy candidate |
|---|---|---|
| Mode 0 normal follow, no ConversationWindow | Player-follow branch; normal zoom 1.0 / clamp 1.5 | User zoom may be active |
| ConversationWindow visible | ConversationWindow coordinates; special zoom to 0.75 | Suspend user zoom |
| Mode 1 overview | map width/12; level paused | Suspend user zoom |
| Mode 2 WorldMapImage reposition | camera-follow block skipped; UI actor drag | Suspend user zoom |
| Renderer reset/transition | reset zoom 1.8; setup/camera lifecycle separately mapped | Reset or retain controller state by explicit policy |
| MobIntro-like focus | No direct identifiers; not mapped | Open |

- **2026-11-25 follow-up:** Identified current ConversationWindow camera branch and mode-2 WorldMapImage drag mode; MobIntro equivalent remains unconfirmed.
