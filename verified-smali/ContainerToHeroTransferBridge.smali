.class public final Lnet/fdgames/mod/ContainerToHeroTransferBridge;
.super Ljava/lang/Object;
.source "ContainerToHeroTransferBridge.java"
.field private static active:Z
.field private static sourceItems:Lnet/fdgames/GameEntities/Helpers/Items;
.field private static destinationItems:Lnet/fdgames/GameEntities/Helpers/Items;
.field private static sourceSlot:I
.field private static destinationSlot:I
.field private static expectedItemId:I

.method private constructor <init>()V
    .locals 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method private static reset()V
    .locals 1
    const/4 v0, 0x0
    sput-boolean v0, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->active:Z
    sput-object v0, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->sourceItems:Lnet/fdgames/GameEntities/Helpers/Items;
    sput-object v0, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->destinationItems:Lnet/fdgames/GameEntities/Helpers/Items;
    const/4 v0, -0x1
    sput v0, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->sourceSlot:I
    sput v0, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->destinationSlot:I
    sput v0, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->expectedItemId:I
    return-void
.end method

.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;ILnet/fdgames/GameEntities/Helpers/Lootable;I)Z
    .locals 8
    invoke-static {}, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->reset()V
    if-eqz p0, :begin_allow
    if-eqz p2, :begin_allow
    if-lez p3, :begin_allow
    if-ltz p1, :begin_allow
    const/16 v0, 0x14
    if-ge p1, v0, :begin_allow
    instance-of v0, p2, Lnet/fdgames/GameEntities/Final/MapContainer;
    if-nez v0, :begin_target
    instance-of v0, p2, Lnet/fdgames/GameWorld/WorldContainer;
    if-nez v0, :begin_target
    goto :begin_allow
    :begin_target
    invoke-static {p3}, Lnet/fdgames/mod/ItemStatusManager;->isStackableItem(I)Z
    move-result v0
    if-nez v0, :begin_allow
    invoke-virtual {p0, p1}, Lnet/fdgames/GameEntities/Helpers/Items;->d(I)I
    move-result v0
    if-ne v0, p3, :begin_allow
    invoke-static {p0, p1, p3}, Lnet/fdgames/mod/ItemStatusManager;->getRecordIfExists(Ljava/lang/Object;II)Lnet/fdgames/mod/ItemStatusManager$ItemRecord;
    move-result-object v0
    if-eqz v0, :begin_allow
    invoke-static {}, Lnet/fdgames/GameWorld/GameData;->O()Lnet/fdgames/GameWorld/GameData;
    move-result-object v1
    if-eqz v1, :begin_block
    iget-object v2, v1, Lnet/fdgames/GameWorld/GameData;->backpack:Lnet/fdgames/GameEntities/Helpers/Items;
    if-eqz v2, :begin_block
    const-string v3, "HERO"
    const-string v4, "PLAYER"
    invoke-static {v2, v3, v4}, Lnet/fdgames/mod/ItemOwnerRegistry;->bindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;
    move-result-object v5
    if-eqz v5, :begin_block
    invoke-static {v2}, Lnet/fdgames/mod/ItemOwnerRegistry;->resolveOwner(Ljava/lang/Object;)Ljava/lang/Object;
    move-result-object v5
    instance-of v6, v5, Lnet/fdgames/mod/ItemOwnerRegistry$OwnerToken;
    if-eqz v6, :begin_block
    check-cast v5, Lnet/fdgames/mod/ItemOwnerRegistry$OwnerToken;
    iget-object v6, v5, Lnet/fdgames/mod/ItemOwnerRegistry$OwnerToken;->ownerType:Ljava/lang/String;
    const-string v7, "HERO"
    invoke-virtual {v7, v6}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v6
    if-eqz v6, :begin_block
    invoke-virtual {v2}, Lnet/fdgames/GameEntities/Helpers/Items;->b()I
    move-result v6
    if-ltz v6, :begin_block
    invoke-virtual {v2, v6}, Lnet/fdgames/GameEntities/Helpers/Items;->d(I)I
    move-result v7
    if-nez v7, :begin_block
    sput-object p0, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->sourceItems:Lnet/fdgames/GameEntities/Helpers/Items;
    sput-object v2, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->destinationItems:Lnet/fdgames/GameEntities/Helpers/Items;
    sput p1, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->sourceSlot:I
    sput v6, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->destinationSlot:I
    sput p3, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->expectedItemId:I
    const/4 v0, 0x1
    sput-boolean v0, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->active:Z
    const-string v0, "CONTAINER_TO_HERO_BEGIN"
    invoke-static {v0, p1, p3}, Lnet/fdgames/mod/ItemStatusDebugLog;->logBoundary(Ljava/lang/String;II)V
    const-string v0, "CONTAINER_TO_HERO_DEST_SLOT_RESERVED"
    invoke-static {v0, v6, p3}, Lnet/fdgames/mod/ItemStatusDebugLog;->logBoundary(Ljava/lang/String;II)V
    const/4 v0, 0x1
    return v0
    :begin_block
    const-string v0, "CONTAINER_TO_HERO_BEGIN_BLOCKED"
    invoke-static {v0, p1, p3}, Lnet/fdgames/mod/ItemStatusDebugLog;->logBoundary(Ljava/lang/String;II)V
    const/4 v0, 0x0
    return v0
    :begin_allow
    const/4 v0, 0x1
    return v0
.end method

.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)Z
    .locals 7
    sget-boolean v0, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->active:Z
    if-eqz v0, :finish_allow
    sget-object v1, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->sourceItems:Lnet/fdgames/GameEntities/Helpers/Items;
    if-ne p0, v1, :finish_fail
    sget v2, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->sourceSlot:I
    if-ne p1, v2, :finish_fail
    sget v3, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->expectedItemId:I
    if-ne p2, v3, :finish_fail
    invoke-virtual {p0, p1}, Lnet/fdgames/GameEntities/Helpers/Items;->d(I)I
    move-result v4
    if-ne v4, p2, :finish_fail
    sget-object v5, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->destinationItems:Lnet/fdgames/GameEntities/Helpers/Items;
    if-eqz v5, :finish_fail
    sget v6, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->destinationSlot:I
    if-ltz v6, :finish_fail
    invoke-virtual {v5, v6}, Lnet/fdgames/GameEntities/Helpers/Items;->d(I)I
    move-result v4
    if-ne v4, p2, :finish_fail
    invoke-static {v5, v6}, Lnet/fdgames/mod/ItemStatusManager;->clearSlot(Ljava/lang/Object;I)V
    invoke-static {p0, p1, p2, v5, v6}, Lnet/fdgames/mod/ItemStatusManager;->transferSlotIfMatches(Ljava/lang/Object;IILjava/lang/Object;I)Z
    move-result v4
    if-eqz v4, :finish_transfer_failed
    const-string v0, "CONTAINER_TO_HERO_TRANSFER_SUCCEEDED"
    invoke-static {v0, v6, p2}, Lnet/fdgames/mod/ItemStatusDebugLog;->logBoundary(Ljava/lang/String;II)V
    invoke-static {}, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->reset()V
    const/4 v0, 0x1
    return v0
    :finish_transfer_failed
    const-string v0, "CONTAINER_TO_HERO_TRANSFER_FAILED"
    invoke-static {v0, v2, p2}, Lnet/fdgames/mod/ItemStatusDebugLog;->logBoundary(Ljava/lang/String;II)V
    invoke-virtual {v5, v6}, Lnet/fdgames/GameEntities/Helpers/Items;->j(I)V
    const-string v0, "CONTAINER_TO_HERO_DEST_ROLLBACK"
    invoke-static {v0, v6, p2}, Lnet/fdgames/mod/ItemStatusDebugLog;->logBoundary(Ljava/lang/String;II)V
    invoke-static {}, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->reset()V
    const/4 v0, 0x0
    return v0
    :finish_fail
    sget-object v5, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->destinationItems:Lnet/fdgames/GameEntities/Helpers/Items;
    if-eqz v5, :finish_fail_reset
    sget v6, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->destinationSlot:I
    if-ltz v6, :finish_fail_reset
    sget v3, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->expectedItemId:I
    invoke-virtual {v5, v6}, Lnet/fdgames/GameEntities/Helpers/Items;->d(I)I
    move-result v4
    if-ne v4, v3, :finish_fail_reset
    invoke-static {v5, v6}, Lnet/fdgames/mod/ItemStatusManager;->clearSlot(Ljava/lang/Object;I)V
    invoke-virtual {v5, v6}, Lnet/fdgames/GameEntities/Helpers/Items;->j(I)V
    const-string v0, "CONTAINER_TO_HERO_DEST_ROLLBACK"
    invoke-static {v0, v6, v3}, Lnet/fdgames/mod/ItemStatusDebugLog;->logBoundary(Ljava/lang/String;II)V
    :finish_fail_reset
    invoke-static {}, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->reset()V
    const/4 v0, 0x0
    return v0
    :finish_allow
    const/4 v0, 0x1
    return v0
.end method

.method public static cancel()V
    .locals 1
    sget-boolean v0, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->active:Z
    if-eqz v0, :cancel_done
    const-string v0, "CONTAINER_TO_HERO_CANCEL"
    invoke-static {v0}, Lnet/fdgames/mod/ItemStatusDebugLog;->logText(Ljava/lang/String;)V
    invoke-static {}, Lnet/fdgames/mod/ContainerToHeroTransferBridge;->reset()V
    :cancel_done
    return-void
.end method
