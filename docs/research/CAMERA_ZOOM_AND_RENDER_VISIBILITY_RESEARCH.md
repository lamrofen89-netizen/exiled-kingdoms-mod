

## Follow-up audit: `visibleToPlayer` is a gameplay-shared state, not a renderer-only flag (2026-11-25)

A direct reference scan of the current archive found reads/writes outside the terrain renderer:
- `GameLevel` resets `visibleToPlayer` while updating map sprites.
- `SkillActions` reads it while selecting/processing actor targets (including summon-related behavior).
- `GameMap` has another visibility read.
- `MonsterSpawn` sets it during spawn/party-related handling.
- The isometric renderer resets it during visibility-list rebuild and sets it true when drawing selected buckets.

This confirms the field is shared with gameplay logic. A far-render extension that merely broadens the candidate range and reuses the existing bucket path can make additional actors' `visibleToPlayer` flags true. That may change skill targeting/selection or other gameplay behavior, not just graphics.

### Design constraint

Do **not** use the existing `visibleToPlayer` field as the sole state for renderer-only far visibility. Any future far-render path should maintain a separate render-only membership/state or carefully preserve/restore the gameplay field, and should be source-audited against the exact consumers. A category-specific hostile/NPC far list alone is not sufficient if it still passes through the existing visibility-flag-mutating bucket draw routine.

- **2026-11-25 follow-up:** Verified current `visibleToPlayer` has gameplay consumers; renderer-only visibility must be separated from shared gameplay visibility state.
