package net.fdgames.mod.forge;

/**
 * Storage-agnostic Forge upgrade status API.
 *
 * This is migration scaffolding only. The adapter must delegate to the existing
 * ItemManager/ItemStatusManager and must not introduce parallel persistence.
 * Read operations must remain read-only and must not create an InstanceId.
 */
public final class ForgeUpgradeState {
    public static final String STATUS_KEY = "FORGE_UPGRADE_LEVEL";
    public static final int MIN_LEVEL = 0;
    public static final int MAX_LEVEL = 6;

    private ForgeUpgradeState() {
    }

    /**
     * Adapter implemented by the game-side bridge after the current Smali
     * signatures have been verified. Owner/slot/itemId must identify the same
     * physical item context used by ItemManager.
     */
    public interface ItemStatusAccess {
        long getStatusValue(Object owner, int identitySlot, int itemId, String key);

        void setStatusValue(
                Object owner,
                int identitySlot,
                int itemId,
                String key,
                long value,
                long expiresAt);
    }

    /** Read-only: returns 0 for invalid context or out-of-range stored data. */
    public static int readLevel(
            ItemStatusAccess access,
            Object owner,
            int identitySlot,
            int itemId) {
        if (!isValidContext(access, owner, identitySlot, itemId)) {
            return 0;
        }
        long raw = access.getStatusValue(owner, identitySlot, itemId, STATUS_KEY);
        if (raw < MIN_LEVEL || raw > MAX_LEVEL) {
            return 0;
        }
        return (int) raw;
    }

    /** Writes only the Forge level status; ItemManager owns identity/persistence. */
    public static boolean writeLevel(
            ItemStatusAccess access,
            Object owner,
            int identitySlot,
            int itemId,
            int level) {
        if (!isValidContext(access, owner, identitySlot, itemId)
                || level < MIN_LEVEL || level > MAX_LEVEL) {
            return false;
        }
        access.setStatusValue(owner, identitySlot, itemId, STATUS_KEY, level, 0L);
        return true;
    }

    /** Valid ItemManager identity slots: bag 0..19, equipment 100..111. */
    public static boolean isValidIdentitySlot(int slot) {
        return (slot >= 0 && slot <= 19) || (slot >= 100 && slot <= 111);
    }

    private static boolean isValidContext(
            ItemStatusAccess access,
            Object owner,
            int identitySlot,
            int itemId) {
        return access != null && owner != null && itemId > 0
                && isValidIdentitySlot(identitySlot);
    }

    /** Presentation helper retained as a pure function. */
    public static String formatSuffix(int level) {
        if (level <= 0 || level > MAX_LEVEL) {
            return "";
        }
        return " +" + level;
    }
}
