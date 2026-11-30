package net.fdgames.mod.weaponfx;

public final class WeaponEnchantmentFXCoreTest {
    private static int checks;
    private static void eq(int expected, int actual, String label) {
        checks++;
        if (expected != actual) throw new AssertionError(label + ": expected=" + expected + " actual=" + actual);
    }
    private static void ok(boolean value, String label) {
        checks++;
        if (!value) throw new AssertionError(label);
    }
    public static void main(String[] args) {
        WeaponEnchantmentFXConfig.setMasterEnabled(false);
        WeaponEnchantmentFXConfig.setFireEnabled(true);
        eq(-1, WeaponEnchantmentFXCore.selectEffect(WeaponEnchantmentFXCore.TYPE_FIRE), "master-off gate");
        WeaponEnchantmentFXConfig.setMasterEnabled(true);
        eq(12, WeaponEnchantmentFXCore.selectEffect(WeaponEnchantmentFXCore.TYPE_FIRE), "fire strip selection");
        eq(-1, WeaponEnchantmentFXCore.selectEffect(WeaponEnchantmentFXCore.TYPE_NORMAL), "normal no effect");
        eq(-1, WeaponEnchantmentFXCore.selectEffect(WeaponEnchantmentFXCore.TYPE_COLD), "cold deferred");
        eq(-1, WeaponEnchantmentFXCore.selectEffect(WeaponEnchantmentFXCore.TYPE_SHOCK), "shock deferred");
        eq(-1, WeaponEnchantmentFXCore.selectEffect(WeaponEnchantmentFXCore.TYPE_DEATH), "death deferred");
        eq(-1, WeaponEnchantmentFXCore.selectEffect(WeaponEnchantmentFXCore.TYPE_TOXIC), "toxic deferred");
        eq(-1, WeaponEnchantmentFXCore.selectEffect(WeaponEnchantmentFXCore.TYPE_SPIRIT), "spirit deferred");
        WeaponEnchantmentFXConfig.setFireEnabled(false);
        eq(-1, WeaponEnchantmentFXCore.selectEffect(WeaponEnchantmentFXCore.TYPE_FIRE), "fire toggle off");
        WeaponEnchantmentFXConfig.setFireEnabled(true);
        ok(WeaponEnchantmentFXConfig.isFireEnabled(), "fire toggle restored");
        System.out.println("WeaponEnchantmentFXCoreTest: " + checks + " PASS");
    }
}
