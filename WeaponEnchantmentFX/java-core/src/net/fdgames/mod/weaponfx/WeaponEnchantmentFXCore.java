package net.fdgames.mod.weaponfx;

/** Pure Java selection core; deliberately independent of LibGDX/game classes. */
public final class WeaponEnchantmentFXCore {
    public static final int TYPE_NORMAL = 0;
    public static final int TYPE_FIRE = 1;
    public static final int TYPE_COLD = 2;
    public static final int TYPE_SHOCK = 3;
    public static final int TYPE_DEATH = 4;
    public static final int TYPE_TOXIC = 5;
    public static final int TYPE_SPIRIT = 6;
    /** Existing GameAssets.s strip indices; -1 means no overlay in prototype v0.1. */
    public static final int EFFECT_NONE = -1;
    public static final int EFFECT_FIRE_SMALL = 12;
    private WeaponEnchantmentFXCore() {}
    public static int selectEffect(int damageType) {
        if (!WeaponEnchantmentFXConfig.isMasterEnabled()) return EFFECT_NONE;
        if (damageType == TYPE_FIRE && WeaponEnchantmentFXConfig.isFireEnabled()) return EFFECT_FIRE_SMALL;
        return EFFECT_NONE;
    }
}
