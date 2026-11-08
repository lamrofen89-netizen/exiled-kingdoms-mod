.class public Lnet/fdgames/mod/CompanionBagTransferBridge;
.super Ljava/lang/Object;
.source "CompanionBagTransferBridge.java"

.field private static active:Z
.field private static sourceItems:Lnet/fdgames/GameEntities/Helpers/Items;
.field private static sourceSlot:I
.field private static expectedItemId:I
.field private static destinationSlot:I

.method private constructor <init>()V
    .locals 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method private static reset()V
    .locals 2
    const/4 v0, 0x0
    sput-boolean v0, Lnet/fdgames/mod/CompanionBagTransferBridge;->active:Z
    const/4 v1, 0x0
    sput-object v1, Lnet/fdgames/mod/CompanionBagTransferBridge;->sourceItems:Lnet/fdgames/GameEntities/Helpers/Items;
    sput v0, Lnet/fdgames/mod/CompanionBagTransferBridge;->sourceSlot:I
    sput v0, Lnet/fdgames/mod/CompanionBagTransferBridge;->expectedItemId:I
    const/4 v0, -0x1
    sput v0, Lnet/fdgames/mod/CompanionBagTransferBridge;->destinationSlot:I
    return-void
.end method

# Start only for a registered COMPANION source with an existing identity record.
.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;II)V
    .locals 6
    invoke-static {}, Lnet/fdgames/mod/CompanionBagTransferBridge;->reset()V
    if-eqz p0, :begin_done
    if-ltz p1, :begin_done
    if-lez p2, :begin_done

    invoke-static {p2}, Lnet/fdgames/Rules/Rules;->f(I)Ljava/lang/Boolean;
    move-result-object v0
    invoke-virtual {v0}, Ljava/lang/Boolean;->booleanValue()Z
    move-result v0
    if-nez v0, :begin_done

    invoke-virtual {p0, p1}, Lnet/fdgames/GameEntities/Helpers/Items;->e(I)Lnet/fdgames/GameEntities/Helpers/Items$ItemsSlot;
    move-result-object v0
    iget v1, v0, Lnet/fdgames/GameEntities/Helpers/Items$ItemsSlot;->itemID:I
    if-ne v1, p2, :begin_done

    invoke-static {p0}, Lnet/fdgames/mod/ItemOwnerRegistry;->resolveOwner(Ljava/lang/Object;)Ljava/lang/Object;
    move-result-object v2
    instance-of v3, v2, Lnet/fdgames/mod/ItemOwnerRegistry$OwnerToken;
    if-eqz v3, :begin_done
    check-cast v2, Lnet/fdgames/mod/ItemOwnerRegistry$OwnerToken;
    iget-object v3, v2, Lnet/fdgames/mod/ItemOwnerRegistry$OwnerToken;->ownerType:Ljava/lang/String;
    if-eqz v3, :begin_done
    const-string v4, "COMPANION"
    invoke-virtual {v4, v3}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v3
    if-eqz v3, :begin_done

    invoke-static {p0, p1, p2}, Lnet/fdgames/mod/ItemStatusManager;->getInstanceIdIfExists(Ljava/lang/Object;II)J
    move-result-wide v4
    const-wide/16 v0, 0x0
    cmp-long v0, v4, v0
    if-lez v0, :begin_done

    sput-object p0, Lnet/fdgames/mod/CompanionBagTransferBridge;->sourceItems:Lnet/fdgames/GameEntities/Helpers/Items;
    sput p1, Lnet/fdgames/mod/CompanionBagTransferBridge;->sourceSlot:I
    sput p2, Lnet/fdgames/mod/CompanionBagTransferBridge;->expectedItemId:I
    const/4 v0, -0x1
    sput v0, Lnet/fdgames/mod/CompanionBagTransferBridge;->destinationSlot:I
    const/4 v0, 0x1
    sput-boolean v0, Lnet/fdgames/mod/CompanionBagTransferBridge;->active:Z
    const-string v0, "CBT_BEGIN_ACCEPTED"
    invoke-static {v0, p1, p2}, Lnet/fdgames/mod/ItemStatusDebugLog;->logBoundary(Ljava/lang/String;II)V

    :begin_done
    return-void
.end method

# Items.a(II)Z calls this only after a new physical slot was populated.
.method public static onBackpackNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V
    .locals 3
    sget-boolean v0, Lnet/fdgames/mod/CompanionBagTransferBridge;->active:Z
    if-eqz v0, :capture_done
    sget v0, Lnet/fdgames/mod/CompanionBagTransferBridge;->expectedItemId:I
    if-ne p1, v0, :capture_done

    invoke-static {}, Lnet/fdgames/GameWorld/GameData;->O()Lnet/fdgames/GameWorld/GameData;
    move-result-object v1
    if-eqz v1, :capture_done
    iget-object v1, v1, Lnet/fdgames/GameWorld/GameData;->backpack:Lnet/fdgames/GameEntities/Helpers/Items;
    if-ne p0, v1, :capture_done

    sget v0, Lnet/fdgames/mod/CompanionBagTransferBridge;->destinationSlot:I
    if-ltz v0, :capture_first
    return-void

    :capture_first
    # The add path selected a physically empty slot. Any pre-existing record there is stale.
    invoke-static {p0, p2}, Lnet/fdgames/mod/ItemStatusManager;->clearSlot(Ljava/lang/Object;I)V
    sput p2, Lnet/fdgames/mod/CompanionBagTransferBridge;->destinationSlot:I
    const-string v2, "CBT_DEST_CAPTURE"
    invoke-static {v2, p2, p1}, Lnet/fdgames/mod/ItemStatusDebugLog;->logBoundary(Ljava/lang/String;II)V

    :capture_done
    return-void
.end method

# Commit only after the exact companion source slot no longer contains the item.
.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;II)V
    .locals 7
    sget-boolean v0, Lnet/fdgames/mod/CompanionBagTransferBridge;->active:Z
    if-eqz v0, :finish_done
    sget-object v1, Lnet/fdgames/mod/CompanionBagTransferBridge;->sourceItems:Lnet/fdgames/GameEntities/Helpers/Items;
    if-ne p0, v1, :finish_reset
    sget v2, Lnet/fdgames/mod/CompanionBagTransferBridge;->sourceSlot:I
    if-ne p1, v2, :finish_reset
    sget v3, Lnet/fdgames/mod/CompanionBagTransferBridge;->expectedItemId:I
    if-ne p2, v3, :finish_reset

    invoke-virtual {p0, p1}, Lnet/fdgames/GameEntities/Helpers/Items;->e(I)Lnet/fdgames/GameEntities/Helpers/Items$ItemsSlot;
    move-result-object v4
    iget v5, v4, Lnet/fdgames/GameEntities/Helpers/Items$ItemsSlot;->itemID:I
    if-eq v5, p2, :finish_reset

    sget v4, Lnet/fdgames/mod/CompanionBagTransferBridge;->destinationSlot:I
    if-ltz v4, :finish_clear_source
    invoke-static {}, Lnet/fdgames/GameWorld/GameData;->O()Lnet/fdgames/GameWorld/GameData;
    move-result-object v5
    if-eqz v5, :finish_clear_source
    iget-object v5, v5, Lnet/fdgames/GameWorld/GameData;->backpack:Lnet/fdgames/GameEntities/Helpers/Items;
    if-eqz v5, :finish_clear_source
    invoke-virtual {v5, v4}, Lnet/fdgames/GameEntities/Helpers/Items;->e(I)Lnet/fdgames/GameEntities/Helpers/Items$ItemsSlot;
    move-result-object v6
    iget v6, v6, Lnet/fdgames/GameEntities/Helpers/Items$ItemsSlot;->itemID:I
    if-ne v6, p2, :finish_clear_source

    invoke-static {p0, p1, p2, v5, v4}, Lnet/fdgames/mod/ItemStatusManager;->transferSlotIfMatches(Ljava/lang/Object;IILjava/lang/Object;I)Z
    move-result v6
    if-eqz v6, :finish_clear_source
    const-string v0, "CBT_TRANSFER_SUCCEEDED"
    invoke-static {v0, v4, p2}, Lnet/fdgames/mod/ItemStatusDebugLog;->logBoundary(Ljava/lang/String;II)V
    goto :finish_reset

    :finish_clear_source
    # Source is physically empty, so its old record can no longer describe a live item.
    invoke-static {p0, p1}, Lnet/fdgames/mod/ItemStatusManager;->clearSlot(Ljava/lang/Object;I)V

    :finish_reset
    invoke-static {}, Lnet/fdgames/mod/CompanionBagTransferBridge;->reset()V
    :finish_done
    return-void
.end method

.method public static cancel()V
    .locals 1
    invoke-static {}, Lnet/fdgames/mod/CompanionBagTransferBridge;->reset()V
    return-void
.end method
