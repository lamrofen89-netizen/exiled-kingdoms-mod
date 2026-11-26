package net.fdgames.mod.forge;

/**
 * Java port of the verified Smali ForgeUpgradeData helper.
 * The adapter is deliberately abstract so the core remains Android/libGDX-free.
 * Reads must never create ItemManager identities; writes may create one only
 * after all eligibility checks have passed.
 */
public final class ForgeUpgradeData {
    public static final String STATUS_KEY = "FORGE_UPGRADE_LEVEL";
    public static final int MIN_LEVEL = 0;
    public static final int MAX_LEVEL = 6;

    private ForgeUpgradeData() {}

    public interface ItemManagerAccess {
        boolean isEquipmentItem(int itemId);
        boolean shouldSkipInstanceId(int itemId);
        long getInstanceIdIfExists(Object owner, int slot, int itemId);
        long getInstanceId(Object owner, int slot, int itemId);
        long getStatusValue(Object owner, int slot, int itemId, String key);
        void setStatus(Object owner, int slot, int itemId, String key, long value, long expiresAt);
        void removeStatus(Object owner, int slot, int itemId, String key);
    }

    /** Read-only; returns 0 for invalid/ineligible identity or missing status. */
    public static int getLevel(ItemManagerAccess api, Object owner, int slot, int itemId) {
        if (!eligibleForRead(api, owner, itemId)) return 0;
        if (api.getInstanceIdIfExists(owner, slot, itemId) <= 0L) return 0;
        long value = api.getStatusValue(owner, slot, itemId, STATUS_KEY);
        if (value < MIN_LEVEL) return 0;
        return value > MAX_LEVEL ? MAX_LEVEL : (int) value;
    }

    /** Writes only to a valid individual equipment item. Creates identity if needed. */
    public static boolean setLevel(ItemManagerAccess api, Object owner, int slot,
            int itemId, int level) {
        if (!eligibleForWrite(api, owner, itemId) || level < MIN_LEVEL || level > MAX_LEVEL)
            return false;
        if (api.getInstanceId(owner, slot, itemId) <= 0L) return false;
        api.setStatus(owner, slot, itemId, STATUS_KEY, level, 0L);
        return true;
    }

    /** Removes the upgrade status without creating an identity. */
    public static void clearLevel(ItemManagerAccess api, Object owner, int slot, int itemId) {
        if (api == null || owner == null || itemId <= 0 || !api.isEquipmentItem(itemId)) return;
        api.removeStatus(owner, slot, itemId, STATUS_KEY);
    }

    /** Armor presentation/stat helper; weapon-only damage upgrades must not add defense. */
    public static int getArmorLevel(ItemManagerAccess api, Object owner, int slot,
            int itemId, int armorBonus) {
        return armorBonus > 0 ? getLevel(api, owner, slot, itemId) : 0;
    }

    private static boolean eligibleForRead(ItemManagerAccess api, Object owner, int itemId) {
        return api != null && owner != null && itemId > 0
                && api.isEquipmentItem(itemId) && !api.shouldSkipInstanceId(itemId);
    }

    private static boolean eligibleForWrite(ItemManagerAccess api, Object owner, int itemId) {
        return eligibleForRead(api, owner, itemId);
    }
}
