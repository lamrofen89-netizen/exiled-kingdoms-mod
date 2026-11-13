.class public final Lnet/fdgames/mod/ShopSaleItemRecordBridge;
.super Ljava/lang/Object;
.source "ShopSaleItemRecordBridge.java"

.method private constructor <init>()V
    .locals 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method public static removeSoldItem(Lnet/fdgames/GameEntities/Helpers/Items;III)V
    .locals 3
    const-string v0, "HERO"
    const-string v1, "PLAYER"
    invoke-static {p0, v0, v1}, Lnet/fdgames/mod/ItemOwnerRegistry;->bindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;
    move-result-object v2
    invoke-virtual {p0, p1}, Lnet/fdgames/GameEntities/Helpers/Items;->f(I)I
    move-result v0
    if-ltz v0, :remove_physical
    if-eqz v2, :clear_items_owner
    invoke-static {v2, v0}, Lnet/fdgames/mod/ItemStatusManager;->clearSlot(Ljava/lang/Object;I)V
    goto :remove_physical
    :clear_items_owner
    invoke-static {p0, v0}, Lnet/fdgames/mod/ItemStatusManager;->clearSlot(Ljava/lang/Object;I)V
    :remove_physical
    invoke-virtual {p0, p1}, Lnet/fdgames/GameEntities/Helpers/Items;->i(I)V
    return-void
.end method
