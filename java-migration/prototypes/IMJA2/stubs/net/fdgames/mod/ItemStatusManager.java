package net.fdgames.mod;
import java.util.HashMap;
import java.util.WeakHashMap;
public final class ItemStatusManager {
    static final WeakHashMap<Object, HashMap> owners = new WeakHashMap<Object, HashMap>();
    public static final class ItemRecord {
        public final int itemId;
        public final long instanceId;
        public final HashMap statuses = new HashMap();
        public ItemRecord(int itemId, long instanceId) { this.itemId=itemId; this.instanceId=instanceId; }
    }
}
