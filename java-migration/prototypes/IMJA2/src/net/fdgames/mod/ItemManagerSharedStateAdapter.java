package net.fdgames.mod;

import java.util.HashMap;
import java.util.WeakHashMap;

/**
 * Prototype adapter for the existing Smali ItemStatusManager state.
 *
 * This class intentionally does not own state or create ItemRecord instances.
 * Callers must pass an already-resolved owner token and invoke it from the
 * existing synchronized ItemStatusManager facade. It is NOT integrated into APK.
 */
public final class ItemManagerSharedStateAdapter {
    private ItemManagerSharedStateAdapter() {}

    @SuppressWarnings("unchecked")
    private static HashMap<Integer, ItemStatusManager.ItemRecord> slots(Object resolvedOwner) {
        if (resolvedOwner == null) return null;
        WeakHashMap<Object, HashMap> owners = ItemStatusManager.owners;
        return (HashMap<Integer, ItemStatusManager.ItemRecord>) owners.get(resolvedOwner);
    }

    /** Removes only the record binding for the given slot; no owner map is created. */
    public static ItemStatusManager.ItemRecord clearSlotRecord(Object resolvedOwner, int slot) {
        HashMap<Integer, ItemStatusManager.ItemRecord> map = slots(resolvedOwner);
        if (map == null) return null;
        return map.remove(Integer.valueOf(slot));
    }

    /**
     * Mirrors current Manager move semantics: if source has a record,
     * remove it and bind that exact object at destination, replacing any
     * destination record. Does not create an owner map.
     */
    public static ItemStatusManager.ItemRecord moveSlotRecord(
            Object resolvedOwner, int sourceSlot, int destinationSlot) {
        HashMap<Integer, ItemStatusManager.ItemRecord> map = slots(resolvedOwner);
        if (map == null) return null;
        ItemStatusManager.ItemRecord source = map.remove(Integer.valueOf(sourceSlot));
        if (source == null) return null;
        map.put(Integer.valueOf(destinationSlot), source);
        return source;
    }

    /** Mirrors current swap semantics, including empty-slot cases, preserving record references. */
    public static void swapSlotRecords(Object resolvedOwner, int slotA, int slotB) {
        HashMap<Integer, ItemStatusManager.ItemRecord> map = slots(resolvedOwner);
        if (map == null) return;
        ItemStatusManager.ItemRecord a = map.get(Integer.valueOf(slotA));
        ItemStatusManager.ItemRecord b = map.get(Integer.valueOf(slotB));
        if (a != null) map.put(Integer.valueOf(slotB), a);
        else map.remove(Integer.valueOf(slotB));
        if (b != null) map.put(Integer.valueOf(slotA), b);
        else map.remove(Integer.valueOf(slotA));
    }
}
