package net.fdgames.mod.forge;

import net.fdgames.mod.ItemStatusManager;

/** Concrete adapter to the current game's Smali ItemStatusManager. */
public final class ForgeItemManagerAdapter implements ForgeUpgradeData.ItemManagerAccess {
    public static final ForgeItemManagerAdapter INSTANCE = new ForgeItemManagerAdapter();
    private ForgeItemManagerAdapter() {}
    @Override public boolean isEquipmentItem(int itemId) { return ItemStatusManager.isEquipmentItem(itemId); }
    @Override public boolean shouldSkipInstanceId(int itemId) { return ItemStatusManager.shouldSkipInstanceId(itemId); }
    @Override public long getInstanceIdIfExists(Object owner,int slot,int itemId) { return ItemStatusManager.getInstanceIdIfExists(owner,slot,itemId); }
    @Override public long getInstanceId(Object owner,int slot,int itemId) { return ItemStatusManager.getInstanceId(owner,slot,itemId); }
    @Override public long getStatusValue(Object owner,int slot,int itemId,String key) { return ItemStatusManager.getStatusValue(owner,slot,itemId,key); }
    @Override public void setStatus(Object owner,int slot,int itemId,String key,long value,long expiresAt) { ItemStatusManager.setStatus(owner,slot,itemId,key,value,expiresAt); }
    @Override public void removeStatus(Object owner,int slot,int itemId,String key) { ItemStatusManager.removeStatus(owner,slot,itemId,key); }
}