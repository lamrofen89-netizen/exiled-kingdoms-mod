package net.fdgames.mod.forge;

/** Small dependency-free smoke test for the migration scaffold. */
public final class ForgeUpgradeStateTest {
    private static final class FakeAccess implements ForgeUpgradeState.ItemStatusAccess {
        long value;

        @Override
        public long getStatusValue(Object owner, int slot, int itemId, String key) {
            return value;
        }

        @Override
        public void setStatusValue(
                Object owner, int slot, int itemId, String key, long value, long expiresAt) {
            this.value = value;
        }
    }

    public static void main(String[] args) {
        FakeAccess access = new FakeAccess();
        Object owner = new Object();

        require(ForgeUpgradeState.writeLevel(access, owner, 0, 123, 3), "valid write");
        require(ForgeUpgradeState.readLevel(access, owner, 0, 123) == 3, "read back");
        require(!ForgeUpgradeState.writeLevel(access, owner, 20, 123, 1), "invalid bag slot");
        require(!ForgeUpgradeState.writeLevel(access, owner, 100, 123, 7), "level cap");
        require(ForgeUpgradeState.readLevel(access, owner, 100, 123) == 0, "invalid context read");
        require("+3".equals(ForgeUpgradeState.formatSuffix(3)), "suffix");
        require("".equals(ForgeUpgradeState.formatSuffix(0)), "zero suffix");
        System.out.println("ForgeUpgradeStateTest: PASS");
    }

    private static void require(boolean condition, String label) {
        if (!condition) {
            throw new AssertionError(label);
        }
    }
}
