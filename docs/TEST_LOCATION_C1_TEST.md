# Dedicated test location: C1_test.tmx

Date: 2026-12-08

## Decision

`C1_test.tmx` is the project's **dedicated experimental/test location**. It is the only approved in-game location for temporary test stock and controlled gameplay experiments unless the owner explicitly designates another isolated test area.

The map metadata currently identifies the in-game area name as **Lannegar Tract**. The uploaded map file is named `C1_test.tmx`; do not confuse its displayed area name with an ordinary production map.

## Verified map contents

The supplied `C1_test.tmx` was inspected directly. Its `data` object group contains 44 objects, including:
- Multiple container/chest objects with item lists.
- Static NPCs and spawned NPCs.
- NPCs with `shop_items` inventories.
- A tagged test crate (`C10_test_crate`) and additional test crate tags.
- A transition object leading to H10.

This structure makes it suitable for controlled testing of item placement in chests/containers and in the inventories or shops of different NPCs. Existing objects and test fixtures should be inspected before reuse; do not assume every current item list is disposable.

## Allowed use

Inside this dedicated location, temporary test content may be placed in:
- Chests and containers.
- Inventories or shop lists of designated test NPCs.
- Dedicated test NPCs and controlled spawn fixtures.

Use distinct tags/names for test fixtures where the map format supports them. Record which object/NPC was changed and the exact item IDs used.

## Prohibited use

- Do not add temporary test items to ordinary production locations such as H10 or Marelle's shop.
- Do not repurpose a production NPC's stock as a test harness.
- Do not change shared vanilla WeaponStats records just to create a visual test.
- Do not leave temporary test IDs, item definitions, shop entries, or map objects behind after an experiment is retired.

## Mandatory experiment lifecycle

1. Assign an experiment ID and state its purpose.
2. Record all target files, item IDs, WeaponStats keys, NPC/container object IDs, and map tags.
3. Keep test data isolated to `C1_test.tmx` and explicitly designated test definitions.
4. Write the rollback plan before applying the experiment.
5. Test only the intended scenarios and record evidence.
6. Remove test stock and temporary definitions after acceptance or cancellation.
7. Search the complete data set for every experiment ID, item ID, custom key, tag, and reference.
8. Verify ordinary maps, shops, and shared definitions are restored.
9. Update the experiment journal and `docs/COLD_START.md`.

## H10 / Marelle lesson

The H10 elemental stock was a temporary WeaponFX test harness accidentally placed in a normal production shop. It survived beyond the experiment and caused misleading equipment-crash diagnostics when one of the test bows was equipped. The user later traced its origin through GitHub history. The H10 stock has been retired; use `C1_test.tmx` for future item/equipment/WeaponFX tests.

## Safety boundary

The dedicated test location is an approved place to experiment, not permission to make untracked changes. Isolation, documentation, rollback, cleanup, and post-cleanup searches remain mandatory.
