# Forge / Кузница: consolidated decisions and handoff

**Consolidated:** 2026-12-16  
**Repository:** `lamrofen89-netizen/exiled-kingdoms-mod`  
**Purpose:** preserve accepted Forge decisions, architecture boundaries, research findings and next steps across dialogue loss.

## 1. Accepted core and non-regression rules

- Forge Core and Forge Badge System v1.2 are closed and user-confirmed. Do not reopen accepted core behavior without a concrete regression.
- ForgeUpgradeData Java Port v3 Production Clean is user-runtime-confirmed and stable (2026-11-27). Temporary Runtime Probe was removed; the Grimoire lag was resolved.
- Per-instance Forge level read/write was confirmed in runtime logs. Maximum Forge level is **6**.
- Badge System v1.2 is user-confirmed working across tested windows; all introduced badges are red. The central equipment literal-range build error was corrected.
- Keep the accepted Forge window/panel appearance stable unless the user explicitly approves a redesign.
- UI/presentation work must not alter ItemManager lifecycle, InstanceId creation, ForgeUpgradeData storage or combat formulas.
- Never create an InstanceId during rendering, diagnostics or tooltip construction.
- Patch archives contain only changed/new files plus a README. Separate static validation, assembly/build and runtime confirmation.

## 2. Storage and identity contract

- Forge level belongs to an individual physical item, not to an item definition.
- Canonical identity is ItemManager's `InstanceId`; Forge data is stored/read through `ForgeUpgradeData` and the ItemManager/ItemStatusManager record path.
- Do not use the legacy `item_upg_<itemId>` model for the current mod: it causes different copies of the same item definition to share upgrade state.
- Do not mutate `Rules.Item` or `WeaponStats` to store per-instance upgrades.
- The level must survive supported owner/slot transfers and save/load through the existing ItemManager record lifecycle.
- Before a read, resolve the real owner and physical slot, verify the itemId physically present there, then read the Forge level. A stale UI selection must not be allowed to display another item's level.
- Hero, Companion, Ground Loot and container presentation paths are distinct; use the correct owner/slot source for each.

## 3. UI and presentation decisions

- Agreed Forge selection cycle: choose an item from the Hero Grimoire, close the Grimoire, show it in the Forge panel, display upgrade description and test costs, allow Cancel to return it to the backpack, Upgrade to apply +1 and show a yellow +N badge, then Finish to return it to the backpack. This was the target interaction contract; do not assume every historical intermediate candidate was runtime-confirmed.
- The accepted Forge panel is the visual reference: shared scale, top-left virtual bounds, explicit actor coordinates, separate card on `windowbg`, semantic styles and explicit text colors, dark icon backing, separate change/cost columns, bottom action row.
- Shared detailed item card source: `Le/a/d/e/t.smali`, method `a(I)V`; parameter table uses `Le/a/d/e/s.a(I)V`.
- Hero Grimoire, Companion Grimoire and Lootable/container details are independent rendering paths. Do not assume fixing one fixes all.
- Companion card integration candidate reads Forge level read-only for bag/equipment and displays +N, weapon min/max damage, Armor and existing positive DamageBonus. ItemManager records and Rules.Item/WeaponStats are not mutated by presentation.
- Lootable/container tooltip path uses `ForgeTooltipBridge`; the selected physical item must be verified before reading level.
- A historical register reuse bug in `GrimoireGearV5.showCard()` caused Forge Level in v1 register to overwrite the constant used for `selArea == 1`, suppressing Select/Drop actions at level 0. The minimal correction restored the constant before comparison. Do not reintroduce the register alias.
- The read-only presentation helper `ForgeItemPresentation` was designed to validate physical itemId before reading level from Items or CharacterInventory canonical equipment slots 100..111. Reuse existing helper APIs; do not duplicate the resolver.

## 4. Stat scope

- Accepted public Forge stat scope is **Armor and Damage**.
- Do not silently add HP, Mana, Resistances or Traits. Any expansion requires a separate explicit design decision.
- Forge stat calculation and refresh must preserve vanilla formulas and existing calculation paths.
- A refresh bridge may trigger recalculation after an equipped item is upgraded; it must not become a reason to rewrite ItemManager lifecycle.
- Elemental damage/resistance integration was identified as the next research task, not as an already approved balance specification. Exact formulas, unlock levels, costs and whether both offense and defense are upgradeable remain undecided until source audit and explicit design approval.

## 5. Badge architecture and boundaries

- Approved architecture: read-only resolver + renderer, with narrow hooks in existing UI paths.
- Resolver determines Forge level using actual owner/physical slot/itemId; renderer draws a single consistent +N badge.
- Reuse `ForgeItemPresentation` where applicable. Never create identity from the UI.
- Do not change ItemManager, ItemStatusManager, ForgeUpgradeData or combat formulas to support badges.
- Do not expand stat contract beyond Armor/Damage as a side effect of badge work.
- Historical Forge Badge System v1.2 checkpoint is closed and user-confirmed; consult the dated audit/patch notes before modifying.

## 6. Roadmap, with approval boundaries

1. **Elemental damage/resistance audit**: inspect current Smali damage, display and resistance paths; map existing game values and Forge per-instance data; propose a design preserving separation. No invented formula or balance.
2. **Upgrade material costs**: exact materials, quantities and progression are undecided.
3. **Separate Forge Skill, three grades**: thresholds, effects and UI are undecided.
4. **Move existing Forge Reputation UI** from Reputation window to School/Mastery window alongside talents. This is relocation of existing reputation presentation, not a new reputation system.
5. **Upgrade path grid/tree**: dependencies and unlock requirements remain to be designed.
6. **Per-item selectable parameters at each upgrade stage (+1, +2, +3...)**: long-term feature. Choices are independently stored per InstanceId and persist through transfers/save-load. Prefer data-driven definitions over per-item Smali hooks.

Tentative idea only: +1 Forge talent per item upgrade was mentioned but **not approved**. Do not implement or balance around it without explicit confirmation.

## 7. External research: TreluzUpgrade (Multiplayer 3.2)

The user supplied `Exiled-Kingdoms-Multiplayer-3.2_src.zip` and specifically requested a full audit of `treluz.mod.TreluzUpgrade`, with findings recorded in the Forge documentation branch for later selective adoption.

Confirmed cross-project architectural conclusion:
- The current mod's ItemManager / ForgeUpgradeData model is the intended storage foundation: upgrade state should be tied to the physical item via InstanceId, not shared by itemId.
- Treluz is a reference implementation to study, not code to transplant wholesale.
- Any reusable Treluz ideas must be checked against current Exiled Kingdoms Smali signatures, owner/slot lifecycle and accepted Forge design before adoption.

Historical audit notes also recorded that the older Treluz-style path used `EkFeat` for logic, `EkUpgradeButton` for the window and `DoUpgradeClick` for execution, with `item_upg_<itemId>` storage and a +6 ceiling. A correctness concern was recorded: itemId-keyed storage conflates separate physical copies. `canUpgrade()` and `tryUpgrade()` both performed resource checks (the latter rechecks), while `REP_smithing` and companion upgrades were not confirmed. These are historical notes from the earlier upgrade-system audit and must not be silently attributed to the exact Treluz class unless verified in its source.

**Evidence limitation:** the detailed method-by-method Treluz audit report is not present in the currently retrievable repository files/context. This README preserves the confirmed architectural conclusions and the historical findings without fabricating missing class/method details. Before adopting a specific Treluz algorithm, reopen the supplied Multiplayer 3.2 archive and record exact class/method evidence in a dated audit.

## 8. Source hierarchy and workflow

1. Current user-supplied Smali archive is authoritative for signatures and behavior.
2. This repository's dated audits and patch ledger document accepted decisions and historical states; always check their source SHA.
3. Decompiled/deobfuscated GitHub repositories and other mods are research references only.
4. Use Python for Smali inspection, editing, patch assembly and static validation.
5. Prefer new helper classes and minimal hooks; preserve original game logic.
6. Check register bounds (especially v0-v15 where the instruction format requires it), literal ranges, labels, invoke word counts, wide pairs, method placement and ZIP CRC.
7. Do not use D8. Do not claim assembly, APK build or runtime testing unless actually performed.
8. Keep patch ZIPs minimal: only new/modified files and README.
9. After meaningful work, update this document, the Forge index and the combined cold-start.

## 9. Primary references

- [Forge roadmap 2026-11-26](../docs/audits/FORGE_ROADMAP_2026-11-26.md)
- [Forge Badge audit 2026-11-26](../docs/audits/FORGE_BADGE_AUDIT_2026-11-26.md)
- [Forge UpgradeData Java Port v3 audit 2026-11-27](../docs/audits/FORGE_UPGRADE_DATA_JAVA_PORT_V3_2026-11-27.md)
- [Forge folder index](README.md)
- [ItemManager architecture and audit status](../docs/ITEM_MANAGER.md)
- [Combined Forge + ItemManager cold start](../docs/COLD_START_FORGE_ITEMMANAGER_2026-12-16.md)
