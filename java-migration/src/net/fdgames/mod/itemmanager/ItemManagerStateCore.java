package net.fdgames.mod.itemmanager;

import java.util.HashMap;
import java.util.Map;
import java.util.WeakHashMap;

/** Pure-Java prototype of deterministic ItemManager state. Not wired to Smali. */
public final class ItemManagerStateCore {
    private final WeakHashMap<Object, Map<Integer, ItemRecord>> owners = new WeakHashMap<Object, Map<Integer, ItemRecord>>();
    private long nextInstanceId = 1L;

    public synchronized ItemRecord getRecord(Object owner, int slot, int itemId, boolean eligible, boolean create) {
        if (owner == null || itemId <= 0) return null;
        if (!eligible) {
            clearSlot(owner, slot);
            return null;
        }
        Map<Integer, ItemRecord> slots = owners.get(owner);
        if (slots == null) {
            if (!create) return null;
            slots = new HashMap<Integer, ItemRecord>();
            owners.put(owner, slots);
        }
        ItemRecord old = slots.get(Integer.valueOf(slot));
        if (old != null && old.itemId == itemId) return old;
        if (!create) return null;
        ItemRecord fresh = new ItemRecord(itemId, nextInstanceId++);
        slots.put(Integer.valueOf(slot), fresh);
        return fresh;
    }

    public synchronized ItemRecord getRecordIfExists(Object owner, int slot, int itemId, boolean eligible) {
        return getRecord(owner, slot, itemId, eligible, false);
    }
    public synchronized ItemRecord getRecordAtSlot(Object owner, int slot) {
        Map<Integer, ItemRecord> m = owner == null ? null : owners.get(owner);
        return m == null ? null : m.get(Integer.valueOf(slot));
    }
    public synchronized long getInstanceIdIfExists(Object owner, int slot, int itemId, boolean eligible) {
        ItemRecord r = getRecord(owner, slot, itemId, eligible, false);
        return r == null ? 0L : r.instanceId;
    }
    public synchronized long getInstanceId(Object owner, int slot, int itemId, boolean eligible) {
        ItemRecord r = getRecord(owner, slot, itemId, eligible, true);
        return r == null ? 0L : r.instanceId;
    }
    public synchronized void setStatus(Object owner, int slot, int itemId, boolean eligible, String key, long value, long expiry) {
        if (key == null) return;
        ItemRecord r = getRecord(owner, slot, itemId, eligible, true);
        if (r != null) r.statuses.put(key, new ItemStatus(value, expiry));
    }
    public synchronized boolean hasStatus(Object owner, int slot, int itemId, boolean eligible, String key) {
        if (key == null) return false;
        ItemRecord r = getRecord(owner, slot, itemId, eligible, false);
        return r != null && r.statuses.containsKey(key);
    }
    public synchronized boolean isStatusActive(Object owner, int slot, int itemId, boolean eligible, String key, long now) {
        if (key == null) return false;
        ItemRecord r = getRecord(owner, slot, itemId, eligible, false);
        ItemStatus s = r == null ? null : r.statuses.get(key);
        return s != null && (s.expiresAt == 0L || now < s.expiresAt);
    }
    public synchronized long getStatusValue(Object owner, int slot, int itemId, boolean eligible, String key) {
        if (key == null) return 0L;
        ItemRecord r = getRecord(owner, slot, itemId, eligible, false);
        ItemStatus s = r == null ? null : r.statuses.get(key);
        return s == null ? 0L : s.value;
    }
    public synchronized long getStatusExpiry(Object owner, int slot, int itemId, boolean eligible, String key) {
        if (key == null) return 0L;
        ItemRecord r = getRecord(owner, slot, itemId, eligible, false);
        ItemStatus s = r == null ? null : r.statuses.get(key);
        return s == null ? 0L : s.expiresAt;
    }
    public synchronized void removeStatus(Object owner, int slot, int itemId, boolean eligible, String key) {
        if (key == null) return;
        ItemRecord r = getRecord(owner, slot, itemId, eligible, false);
        if (r != null) r.statuses.remove(key);
    }
    public synchronized void clearSlot(Object owner, int slot) {
        Map<Integer, ItemRecord> m = owner == null ? null : owners.get(owner);
        if (m != null) m.remove(Integer.valueOf(slot));
    }
    public synchronized void clearOwner(Object owner) { if (owner != null) owners.remove(owner); }
    public synchronized void moveSlot(Object owner, int source, int destination) {
        Map<Integer, ItemRecord> m = owner == null ? null : owners.get(owner);
        if (m == null) return;
        ItemRecord r = m.remove(Integer.valueOf(source));
        if (r != null) m.put(Integer.valueOf(destination), r);
    }
    public synchronized void swapSlots(Object owner, int aSlot, int bSlot) {
        if (owner == null || aSlot == bSlot) return;
        Map<Integer, ItemRecord> m = owners.get(owner);
        if (m == null) return;
        ItemRecord a = m.remove(Integer.valueOf(aSlot));
        ItemRecord b = m.remove(Integer.valueOf(bSlot));
        if (a != null) m.put(Integer.valueOf(bSlot), a);
        if (b != null) m.put(Integer.valueOf(aSlot), b);
    }
    /** Destination physical emptiness is a caller precondition, matching the current Smali API. */
    public synchronized void transferSlot(Object sourceOwner, int sourceSlot, Object destinationOwner, int destinationSlot) {
        if (sourceOwner == null || destinationOwner == null) return;
        Map<Integer, ItemRecord> source = owners.get(sourceOwner);
        if (source == null) return;
        ItemRecord r = source.get(Integer.valueOf(sourceSlot));
        if (r == null) return;
        Map<Integer, ItemRecord> destination = owners.get(destinationOwner);
        if (destination == null) {
            destination = new HashMap<Integer, ItemRecord>();
            owners.put(destinationOwner, destination);
        }
        destination.remove(Integer.valueOf(destinationSlot));
        source.remove(Integer.valueOf(sourceSlot));
        destination.put(Integer.valueOf(destinationSlot), r);
    }
    /**
     * Validated two-way slot exchange matching the current Smali behavior.
     * expectedSourceRecordItemId and expectedDestinationRecordItemId are physical
     * itemIds observed by the adapter after the game mutation.
     * Records with mismatched itemIds are cleared; only matching records move.
     */
    public synchronized void swapSlotsAcrossOwnersValidated(Object sourceOwner, int sourceSlot,
            int expectedSourceRecordItemId, Object destinationOwner, int destinationSlot,
            int expectedDestinationRecordItemId) {
        if (sourceOwner == null || destinationOwner == null) return;
        Map<Integer, ItemRecord> source = owners.get(sourceOwner);
        if (source == null) {
            source = new HashMap<Integer, ItemRecord>();
            owners.put(sourceOwner, source);
        }
        Map<Integer, ItemRecord> destination = owners.get(destinationOwner);
        if (destination == null) {
            destination = new HashMap<Integer, ItemRecord>();
            owners.put(destinationOwner, destination);
        }
        ItemRecord sourceRecord = source.get(Integer.valueOf(sourceSlot));
        ItemRecord destinationRecord = destination.get(Integer.valueOf(destinationSlot));
        boolean sourceMatches = sourceRecord != null
                && sourceRecord.itemId == expectedSourceRecordItemId;
        boolean destinationMatches = destinationRecord != null
                && destinationRecord.itemId == expectedDestinationRecordItemId;
        source.remove(Integer.valueOf(sourceSlot));
        destination.remove(Integer.valueOf(destinationSlot));
        if (sourceMatches) destination.put(Integer.valueOf(destinationSlot), sourceRecord);
        if (destinationMatches) source.put(Integer.valueOf(sourceSlot), destinationRecord);
    }

    /**
     * Validated transfer matching ItemStatusManager.transferSlotIfMatches semantics.
     * Owners are assumed to be already-resolved stable owner tokens. The physical
     * destination itemId is supplied by the game adapter; zero means empty/unknown.
     * On success, source record moves unchanged. On failure, source remains intact.
     */
    public synchronized boolean transferSlotIfMatches(Object sourceOwner, int sourceSlot,
            int expectedItemId, Object destinationOwner, int destinationSlot,
            int physicalDestinationItemId) {
        if (sourceOwner == null || destinationOwner == null) return false;
        Map<Integer, ItemRecord> source = owners.get(sourceOwner);
        if (source == null) return false;
        ItemRecord record = source.get(Integer.valueOf(sourceSlot));
        if (record == null || record.itemId != expectedItemId) return false;

        Map<Integer, ItemRecord> destination = owners.get(destinationOwner);
        ItemRecord destinationRecord = destination == null ? null
                : destination.get(Integer.valueOf(destinationSlot));
        if (destinationRecord != null) {
            // A matching record is considered occupied. A mismatched record can
            // be stale only if the physical destination now contains expectedItemId.
            if (destinationRecord.itemId == expectedItemId
                    || physicalDestinationItemId != expectedItemId) return false;
            destination.remove(Integer.valueOf(destinationSlot));
        }
        if (destination == null) {
            destination = new HashMap<Integer, ItemRecord>();
            owners.put(destinationOwner, destination);
        }
        source.remove(Integer.valueOf(sourceSlot));
        destination.put(Integer.valueOf(destinationSlot), record);
        return true;
    }

    public synchronized void resetForNewGame() { owners.clear(); nextInstanceId = 1L; }

    public static final class ItemRecord {
        public final int itemId;
        public final long instanceId;
        public final Map<String, ItemStatus> statuses = new HashMap<String, ItemStatus>();
        ItemRecord(int id, long instance) { itemId = id; instanceId = instance; }
    }
    public static final class ItemStatus {
        public final long value, expiresAt;
        ItemStatus(long v, long e) { value = v; expiresAt = e; }
    }
}
