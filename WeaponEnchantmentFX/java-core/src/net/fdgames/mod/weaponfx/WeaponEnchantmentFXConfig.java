package net.fdgames.mod.weaponfx;

/** Lightweight runtime configuration. No game API dependencies. */
public final class WeaponEnchantmentFXConfig {
    private static volatile boolean masterEnabled = false;
    private static volatile boolean fireEnabled = true;
    private WeaponEnchantmentFXConfig() {}
    public static boolean isMasterEnabled() { return masterEnabled; }
    public static void setMasterEnabled(boolean enabled) { masterEnabled = enabled; }
    public static boolean isFireEnabled() { return fireEnabled; }
    public static void setFireEnabled(boolean enabled) { fireEnabled = enabled; }
}
