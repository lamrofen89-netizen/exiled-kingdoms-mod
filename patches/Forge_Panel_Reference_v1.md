# Forge panel patch — accepted UI reference

Date: 2026-11-22

## Artifact

- User-supplied patch: `forge_panel_patch.zip`
- ZIP SHA-256: `363e2a7187e112a9ed8022f3281395aecaa55768e34c9778b2acb4a54dc7e93a`
- Payload files: 3
- All three payloads match the current user-supplied `smali.zip` byte-for-byte.
- This is a patch reference / integrated source snapshot. Do not reapply over the current source; its files are already present exactly.

| File | SHA-256 |
|---|---|
| `smali/e/a/d/ForgeWindow.smali` | `0866b4cf73c7468a349148ce9a93482a307a95baa8058451efffb0b187ee4669` |
| `smali/e/a/d/ForgeWindow$Close.smali` | `3b56a800c70bada3a4ddf0c7963eeea6fe3e2fd4f4256784796ea6bdc20e184f` |
| `smali/net/fdgames/mod/ForgeAssets.smali` | `62d2f708e4e736a8d65d479c7cc4680c428378e1c5324eb5a6b4bbc92600aadc` |

## Runtime evidence

The user supplied a screenshot of the running Forge window after applying this panel patch. The screenshot confirms that the panel is legible and visually composed as intended:

- centered maroon title;
- reputation line in dark text;
- selected item icon on a dark plate, with name and current/next upgrade levels;
- separate change and cost columns;
- action buttons aligned along the bottom of the parchment panel;
- the large forge navigation buttons remain outside the information panel.

This is user-provided runtime evidence for the displayed panel state. It does not establish successful build/test of unrelated or later changes.

## UI construction rules learned from this accepted panel

Use this implementation as the reference when building future Forge subpanels and similar parchment UI:

1. **Separate the visual layers.** The full-screen Forge window owns the background; the information card is a separate `Table` with the skin's `windowbg` drawable. Do not mix card background and full-screen background actors.
2. **Use one shared scale and virtual coordinate system.** Derive the scale from screen dimensions (720p height / 1280 width), store it once, and convert every panel child through one bounds helper. Avoid scattered device-specific pixel constants.
3. **Anchor the card from its top-left.** The helper accepts virtual `x, yTop, width, height` and converts top-origin coordinates to Scene2D bottom-origin coordinates. This makes the layout readable and prevents accidental left/top drift.
4. **Position content deliberately.** The panel uses a child `Group` and explicit bounds for the title, reputation, item image, labels, columns and buttons. Do not rely on an underconstrained Table to guess the visual arrangement.
5. **Use semantic font styles.** The title uses the named skin style `menuLabelStrongVeryLargeStyle`; standard labels use `GameAssets.S` with explicit markup colors such as `[BLACK]` and `[MAROON]`. Never assume a global skin label color will contrast with parchment.
6. **Give item art its own backing plate.** The icon sits over a dedicated dark translucent plate created by `ForgeAssets.plate()`; the plate and item icon are separate actors, allowing the icon to remain readable.
7. **Keep columns and actions visually distinct.** Stat changes and costs are separate label groups; action buttons share a common width/height and bottom alignment.
8. **Keep reusable assets out of the window logic.** Texture creation and drawable construction belong in `ForgeAssets`, not inside every panel update.
9. **Keep text literal and localized.** Use actual UTF-8 strings in Smali. Do not double-escape Unicode sequences (for example, a literal `\\u0412` is not the Russian letter В).
10. **Treat screenshot acceptance as a layout baseline.** Future changes must preserve readable contrast, card bounds, title alignment, icon plate, columns and bottom action row unless the user explicitly approves a redesign.

## Current status

- The panel layout is accepted by the user as the visual reference.
- The three payload files are integrated exactly in the current Smali archive.
- No additional code was changed by this registry entry.
