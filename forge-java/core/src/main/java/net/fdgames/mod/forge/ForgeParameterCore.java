package net.fdgames.mod.forge;

/** Pure presentation-description logic ported from the verified ForgeParameterBridge behavior. */
public final class ForgeParameterCore {
    private ForgeParameterCore() {}

    public static String describe(int armorBonus, boolean hasWeaponStats, int minDamage,
            int maxDamage, int damageBonus, int upgradeLevel, boolean preview) {
        StringBuilder out = new StringBuilder();
        if (armorBonus > 0) {
            out.append("Броня: ").append(armorBonus + upgradeLevel);
            if (!preview) out.append(" (+1)");
        }
        if (hasWeaponStats && minDamage >= 0 && maxDamage > 0) {
            if (out.length() > 0) out.append('\n');
            out.append("[BLACK]Урон: ").append(minDamage + upgradeLevel)
                    .append('-').append(maxDamage + upgradeLevel);
            if (!preview) out.append(" (+1)");
            out.append("[]");
            return out.toString();
        }
        if (damageBonus > 0) {
            damageBonus += upgradeLevel;
            if (out.length() > 0) out.append('\n');
            out.append("[BLACK]Урон: ").append(damageBonus);
            if (!preview) out.append(" (+1)");
        }
        if (out.length() == 0) out.append("Нет параметров\nдля улучшения");
        out.append("[]");
        return out.toString();
    }
}
