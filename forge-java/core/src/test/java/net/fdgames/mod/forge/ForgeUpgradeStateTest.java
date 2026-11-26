package net.fdgames.mod.forge;

/** Small dependency-free smoke test for the migration scaffold. */
public final class ForgeUpgradeStateTest {
    private static final class FakeAccess implements ForgeUpgradeState.ItemStatusAccess {
        long value;
        int reads;
        int writes;
        String lastKey;
        long lastExpiresAt;

        @Override
        public long getStatusValue(Object owner, int slot, int itemId, String key) {
            reads++;
            lastKey = key;
            return value;
        }

        @Override
        public void setStatusValue(
                Object owner, int slot, int itemId, String key, long value, long expiresAt) {
            writes++;
            this.value = value;
            lastKey = key;
            lastExpiresAt = expiresAt;
        }
    }

    public static void main(String[] args) {
        FakeAccess access = new FakeAccess();
        Object owner = new Object();

        require(ForgeUpgradeState.writeLevel(access, owner, 0, 123, 3), "valid write");
        require(access.writes == 1, "write count");
        require(access.lastKey.equals(ForgeUpgradeState.STATUS_KEY), "status key");
        require(access.lastExpiresAt == 0L, "non-expiring status");
        require(ForgeUpgradeState.readLevel(access, owner, 0, 123) == 3, "read back");

        require(ForgeUpgradeState.writeLevel(access, owner, 19, 123, 6), "last bag slot");
        require(ForgeUpgradeState.writeLevel(access, owner, 100, 123, 1), "first equipment slot");
        require(ForgeUpgradeState.writeLevel(access, owner, 111, 123, 2), "last equipment slot");
        require(!ForgeUpgradeState.writeLevel(access, owner, 20, 123, 1), "invalid bag slot");
        require(!ForgeUpgradeState.writeLevel(access, owner, 99, 123, 1), "invalid equipment gap");
        require(!ForgeUpgradeState.writeLevel(access, owner, 112, 123, 1), "invalid equipment slot");
        require(!ForgeUpgradeState.writeLevel(access, owner, 0, 123, -1), "negative level");
        require(!ForgeUpgradeState.writeLevel(access, owner, 0, 123, 7), "level cap");
        require(!ForgeUpgradeState.writeLevel(access, owner, 0, 0, 1), "invalid item id");
        require(!ForgeUpgradeState.writeLevel(access, null, 0, 123, 1), "null owner");
        require(!ForgeUpgradeState.writeLevel(null, owner, 0, 123, 1), "null access");

        require(ForgeUpgradeState.readLevel(access, owner, 100, 123) == 2, "valid equipment read");
        require(ForgeUpgradeState.readLevel(access, owner, 100, 0) == 0, "invalid context read");
        access.value = 99;
        require(ForgeUpgradeState.readLevel(access, owner, 0, 123) == 0, "out-of-range stored level");
        access.value = -1;
        require(ForgeUpgradeState.readLevel(access, owner, 0, 123) == 0, "negative stored level");

        require(" +1".equals(ForgeUpgradeState.formatSuffix(1)), "level one suffix");
        require(" +3".equals(ForgeUpgradeState.formatSuffix(3)), "level three suffix");
        require(" +6".equals(ForgeUpgradeState.formatSuffix(6)), "max suffix");
        require("".equals(ForgeUpgradeState.formatSuffix(0)), "zero suffix");
        require("".equals(ForgeUpgradeState.formatSuffix(-1)), "negative suffix");
        require("".equals(ForgeUpgradeState.formatSuffix(7)), "above cap suffix");

        System.out.println("ForgeUpgradeStateTest: PASS");
    }

    private static void require(boolean condition, String label) {
        if (!condition) {
            throw new AssertionError(label);
        }
    }
}
