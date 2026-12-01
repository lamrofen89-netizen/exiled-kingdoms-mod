# Stage28 Cold Start — Flame Amplitude / Minimum Anchors
Date: 2026-12-01
Branch: weapon-enchantment-fx

Research-only sweep: 227 occupied cells, 2,043 variants. Alpha threshold >8; components below 3 pixels removed. Verified atlas grid slicing from dimensions: 9 columns x 11 rows for standard dagger/staff/battleaxe atlases; 4x5 crossbow. This corrects reversed grid declarations in Stage27's script, so Stage28 aggregates are not a strict cross-stage numerical comparison.

Amplitude multipliers:
- 0.75: mean 28,989 overlay alpha sum / 596 pixels alpha>8
- 1.00: 38,805 / 612
- 1.25: 48,600 / 644

Minimum anchor floor:
- 3: 38,347 / 611
- 5: 38,730 / 616
- 8: 39,316 / 625

Amplitude strongly controls density (~±25%). Raising minimum anchor floor 3→8 gives only ~2.5% mean alpha increase; no global high floor accepted. No winner. Next visual review should prioritize sparse dagger/crossbow masks, comparing amplitude 0.75/1.0/1.25 and min 3/5.

Package ZIP CRC PASS; SHA-256 61d55fb705ccc1088567de06bbe5e084149c948131f8baba87bb957d06b431b1.
No runtime/Java/Smali/native texture/APK/in-game modifications or tests.


## Stage29 follow-up
Stage29 tested 69 real dagger cells with 25 anchor/height/glow variants. Small-mask coverage increases substantially, but visual output still resembles narrow strokes/glow. No variant accepted. Next: Stage30 geometry-focused flame-tongue shapes. See `STAGE29_COLD_START.md` and report.
