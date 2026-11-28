package net.fdgames.mod;

import java.util.HashMap;
import java.util.WeakHashMap;

/**
 * Pure mutation core for the validated cross-owner slot-record swap.
 * Owner resolution, synchronization, and diagnostics remain in Smali.
 *
 * The operation snapshots both slot records, removes both old bindings, then
 * rebinds only records whose itemId matches the expected pre-mutation itemId.
 * It intentionally preserves the exact ItemRecord references.
 */
public final class ItemManagerValidatedSwapCore {
    private ItemManagerValidatedSwapCore() {}

    public static final int SOURCE_RECORD_MATCH = 1;
    public static final int DEST_RECORD_MATCH = 1 << 1;
    public static final int SOURCE_RECORD_MISMATCH = 1 << 2;
    public static final int DEST_RECORD_MISMATCH = 1 << 3;
    public static final int INVALID_OWNER = 1 << 4;

    public static int swapValidated(
            WeakHashMap<Object, HashMap<Integer, ItemStatusManager.ItemRecord>> owners,
            Object sourceOwner,
            int sourceSlot,
            int expectedSourceItemId,
            Object destinationOwner,
            int destinationSlot,
            int expectedDestinationItemId) {

        if (sourceOwner == null || destinationOwner == null) return INVALID_OWNER;

        HashMap<Integer, ItemStatusManager.ItemRecord> sourceMap = owners.get(sourceOwner);
        if (sourceMap == null) {
            sourceMap = new HashMap<>();
            owners.put(sourceOwner, sourceMap);
        }

        HashMap<Integer, ItemStatusManager.ItemRecord> destinationMap;
        if (sourceOwner == destinationOwner) {
            destinationMap = sourceMap;
        } else {
            destinationMap = owners.get(destinationOwner);
            if (destinationMap == null) {
                destinationMap = new HashMap<>();
                owners.put(destinationOwner, destinationMap);
            }
        }

        ItemStatusManager.ItemRecord sourceRecord = sourceMap.get(sourceSlot);
        ItemStatusManager.ItemRecord destinationRecord = destinationMap.get(destinationSlot);

        int result = 0;
        boolean sourceMatches = sourceRecord != null
                && sourceRecord.itemId == expectedSourceItemId;
        boolean destinationMatches = destinationRecord != null
                && destinationRecord.itemId == expectedDestinationItemId;

        if (sourceMatches) result |= SOURCE_RECORD_MATCH;
        else if (sourceRecord != null) result |= SOURCE_RECORD_MISMATCH;

        if (destinationMatches) result |= DEST_RECORD_MATCH;
        else if (destinationRecord != null) result |= DEST_RECORD_MISMATCH;

        sourceMap.remove(sourceSlot);
        destinationMap.remove(destinationSlot);

        if (sourceMatches) destinationMap.put(destinationSlot, sourceRecord);
        if (destinationMatches) sourceMap.put(sourceSlot, destinationRecord);

        return result;
    }
}
