package net.fdgames.mod.weaponfx.runtime;

import com.badlogic.gdx.graphics.g2d.Batch;
import com.badlogic.gdx.graphics.g2d.TextureRegion;
import net.fdgames.GameEntities.Character;
import net.fdgames.GameEntities.Final.Player;
import net.fdgames.GameEntities.Helpers.Damage.DamageType;
import net.fdgames.Rules.WeaponStats;
import net.fdgames.assets.EffectAnimation;
import net.fdgames.assets.GameAssets;
import net.fdgames.mod.weaponfx.WeaponEnchantmentFXCore;
import net.fdgames.mod.weaponfx.WeaponEnchantmentFXConfig;

/** Runtime bridge. The caller supplies an actor-relative anchor from the same Character Smali method. */
public final class WeaponEnchantmentFXRuntime {
    // Calibration values are intentionally isolated. First in-game pass will adjust these.
    public static volatile float fireOffsetX = 0f;
    public static volatile float fireOffsetY = 0f;
    private static volatile String lastClassification = "";
    private static boolean loggedFailure;
    private WeaponEnchantmentFXRuntime() {}

    public static void draw(Character actor, Batch batch, float scale, float anchorX, float anchorY, float animationTime) {
        if (!WeaponEnchantmentFXConfig.isMasterEnabled() || actor == null || batch == null || !(actor instanceof Player)) return;
        try {
            if (actor.sheet == null) return;
            WeaponStats stats = actor.sheet.L();
            if (stats == null || stats.damageType == null) return;
            DamageType type = stats.damageType;
            int coreType = mapType(type);
            String classification = type.name();
            if (!classification.equals(lastClassification)) {
                lastClassification = classification;
                WeaponEnchantmentFXLog.log("classification=" + classification + " actor=" + actor.getClass().getName());
            }
            int effectIndex = WeaponEnchantmentFXCore.selectEffect(coreType);
            if (effectIndex < 0 || GameAssets.s == null || effectIndex >= GameAssets.s.length) return;
            EffectAnimation effect = GameAssets.s[effectIndex];
            if (effect == null || effect.animation == null) return;
            TextureRegion frame = (TextureRegion) effect.animation.getKeyFrame(animationTime);
            if (frame == null) return;
            float w = frame.getRegionWidth() * scale;
            float h = frame.getRegionHeight() * scale;
            float x = anchorX - w * 0.5f + fireOffsetX * scale;
            float y = anchorY - h * 0.5f + fireOffsetY * scale;
            batch.draw(frame, x, y, w, h);
        } catch (Throwable error) {
            if (!loggedFailure) {
                loggedFailure = true;
                WeaponEnchantmentFXLog.log("render failure=" + error.getClass().getName() + ":" + error.getMessage());
            }
            // FX is strictly cosmetic. Never allow a render helper failure to escape into game rendering.
        }
    }

    private static int mapType(DamageType type) {
        if (type == null) return WeaponEnchantmentFXCore.TYPE_NORMAL;
        switch (type.name()) {
            case "Fire": return WeaponEnchantmentFXCore.TYPE_FIRE;
            case "Cold": return WeaponEnchantmentFXCore.TYPE_COLD;
            case "Shock": return WeaponEnchantmentFXCore.TYPE_SHOCK;
            case "Death": return WeaponEnchantmentFXCore.TYPE_DEATH;
            case "Toxic": return WeaponEnchantmentFXCore.TYPE_TOXIC;
            case "Spirit": return WeaponEnchantmentFXCore.TYPE_SPIRIT;
            default: return WeaponEnchantmentFXCore.TYPE_NORMAL;
        }
    }
}
