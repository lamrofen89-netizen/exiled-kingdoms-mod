.class public final Lnet/fdgames/mod/HeroToCompanionTransferBridge;
.super Ljava/lang/Object;
.source "HeroToCompanionTransferBridge.java"

.field private static active:Z
.field private static sourceItems:Lnet/fdgames/GameEntities/Helpers/Items;
.field private static sourceSlot:I
.field private static expectedItemId:I
.field private static destinationItems:Lnet/fdgames/GameEntities/Helpers/Items;
.field private static destinationSlot:I

.method private constructor <init>()V
    .locals 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method private static reset()V
    .locals 2
    const/4 v0, 0x0
    sput-boolean v0, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->active:Z
    const/4 v1, 0x0
    sput-object v1, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->sourceItems:Lnet/fdgames/GameEntities/Helpers/Items;
    sput-object v1, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->destinationItems:Lnet/fdgames/GameEntities/Helpers/Items;
    sput v0, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->sourceSlot:I
    sput v0, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->expectedItemId:I
    const/4 v0, -0x1
    sput v0, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->destinationSlot:I
    return-void
.end method

# Starts only for a non-stackable transfer from the hero backpack to a registered companion bag.
.method public static begin(Lnet/fdgames/GameEntities/Helpers/Items;Lnet/fdgames/GameEntities/Helpers/Items;I)V
    .locals 8
    invoke-static {}, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->reset()V
    if-eqz p0, :begin_done
    if-eqz p1, :begin_done
    if-lez p2, :begin_done

    invoke-static {p2}, Lnet/fdgames/Rules/Rules;->f(I)Ljava/lang/Boolean;
    move-result-object v0
    invoke-virtual {v0}, Ljava/lang/Boolean;->booleanValue()Z
    move-result v0
    if-nez v0, :begin_done

    invoke-static {p0}, Lnet/fdgames/mod/ItemOwnerRegistry;->resolveOwner(Ljava/lang/Object;)Ljava/lang/Object;
    move-result-object v1
    instance-of v2, v1, Lnet/fdgames/mod/ItemOwnerRegistry$OwnerToken;
    if-eqz v2, :begin_done
    check-cast v1, Lnet/fdgames/mod/ItemOwnerRegistry$OwnerToken;
    iget-object v2, v1, Lnet/fdgames/mod/ItemOwnerRegistry$OwnerToken;->ownerType:Ljava/lang/String;
    const-string v3, "HERO"
    invoke-virtual {v3, v2}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v2
    if-eqz v2, :begin_done

    invoke-static {p1}, Lnet/fdgames/mod/ItemOwnerRegistry;->resolveOwner(Ljava/lang/Object;)Ljava/lang/Object;
    move-result-object v1
    instance-of v2, v1, Lnet/fdgames/mod/ItemOwnerRegistry$OwnerToken;
    if-eqz v2, :begin_done
    check-cast v1, Lnet/fdgames/mod/ItemOwnerRegistry$OwnerToken;
    iget-object v2, v1, Lnet/fdgames/mod/ItemOwnerRegistry$OwnerToken;->ownerType:Ljava/lang/String;
    const-string v3, "COMPANION"
    invoke-virtual {v3, v2}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v2
    if-eqz v2, :begin_done

    invoke-virtual {p0, p2}, Lnet/fdgames/GameEntities/Helpers/Items;->f(I)I
    move-result v4
    if-ltz v4, :begin_done
    invoke-virtual {p0, v4}, Lnet/fdgames/GameEntities/Helpers/Items;->d(I)I
    move-result v5
    if-ne v5, p2, :begin_done

    invoke-static {p0, v4, p2}, Lnet/fdgames/mod/ItemStatusManager;->getInstanceId(Ljava/lang/Object;II)J
    move-result-wide v6
    const-wide/16 v0, 0x0
    cmp-long v0, v6, v0
    if-lez v0, :begin_done

    sput-object p0, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->sourceItems:Lnet/fdgames/GameEntities/Helpers/Items;
    sput-object p1, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->destinationItems:Lnet/fdgames/GameEntities/Helpers/Items;
    sput v4, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->sourceSlot:I
    sput p2, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->expectedItemId:I
    const/4 v0, -0x1
    sput v0, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->destinationSlot:I
    const/4 v0, 0x1
    sput-boolean v0, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->active:Z
    const-string v0, "HTC_BEGIN_ACCEPTED"
    invoke-static {v0, v4, p2}, Lnet/fdgames/mod/ItemStatusDebugLog;->logBoundary(Ljava/lang/String;II)V

    :begin_done
    return-void
.end method

# Called after Items.a(II)Z physically inserts a new non-stackable item slot.
.method public static onCompanionNewSlot(Lnet/fdgames/GameEntities/Helpers/Items;II)V
    .locals 3
    sget-boolean v0, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->active:Z
    if-eqz v0, :capture_done
    sget-object v0, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->destinationItems:Lnet/fdgames/GameEntities/Helpers/Items;
    if-ne p0, v0, :capture_done
    sget v0, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->expectedItemId:I
    if-ne p1, v0, :capture_done
    sget v0, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->destinationSlot:I
    if-ltz v0, :capture_first
    return-void

    :capture_first
    invoke-virtual {p0, p2}, Lnet/fdgames/GameEntities/Helpers/Items;->d(I)I
    move-result v1
    if-ne v1, p1, :capture_done
    invoke-static {p0, p2}, Lnet/fdgames/mod/ItemStatusManager;->clearSlot(Ljava/lang/Object;I)V
    sput p2, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->destinationSlot:I
    const-string v2, "HTC_DEST_CAPTURE"
    invoke-static {v2, p2, p1}, Lnet/fdgames/mod/ItemStatusDebugLog;->logBoundary(Ljava/lang/String;II)V

    :capture_done
    return-void
.end method

.method public static finish(Lnet/fdgames/GameEntities/Helpers/Items;I)V
    .locals 8
    sget-boolean v0, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->active:Z
    if-eqz v0, :finish_done
    sget-object v1, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->sourceItems:Lnet/fdgames/GameEntities/Helpers/Items;
    if-ne p0, v1, :finish_reset
    sget v2, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->expectedItemId:I
    if-ne p1, v2, :finish_reset

    sget v3, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->sourceSlot:I
    invoke-virtual {p0, v3}, Lnet/fdgames/GameEntities/Helpers/Items;->d(I)I
    move-result v4
    if-ne v4, p1, :source_removed
    const-string v0, "HTC_SOURCE_STILL_PRESENT"
    invoke-static {v0, v3, p1}, Lnet/fdgames/mod/ItemStatusDebugLog;->logBoundary(Ljava/lang/String;II)V
    goto :finish_reset

    :source_removed
    sget v5, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->destinationSlot:I
    if-ltz v5, :finish_preserve
    sget-object v6, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->destinationItems:Lnet/fdgames/GameEntities/Helpers/Items;
    if-eqz v6, :finish_preserve
    invoke-virtual {v6, v5}, Lnet/fdgames/GameEntities/Helpers/Items;->d(I)I
    move-result v7
    if-ne v7, p1, :finish_preserve

    invoke-static {p0, v3, p1, v6, v5}, Lnet/fdgames/mod/ItemStatusManager;->transferSlotIfMatches(Ljava/lang/Object;IILjava/lang/Object;I)Z
    move-result v7
    if-eqz v7, :finish_preserve
    const-string v0, "HTC_TRANSFER_SUCCEEDED"
    invoke-static {v0, v5, p1}, Lnet/fdgames/mod/ItemStatusDebugLog;->logBoundary(Ljava/lang/String;II)V
    goto :finish_reset

    :finish_preserve
    const-string v0, "HTC_TRANSFER_FAILED_RECORD_PRESERVED"
    invoke-static {v0, v3, p1}, Lnet/fdgames/mod/ItemStatusDebugLog;->logBoundary(Ljava/lang/String;II)V

    :finish_reset
    invoke-static {}, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->reset()V
    :finish_done
    return-void
.end method

.method public static cancel()V
    .locals 1
    invoke-static {}, Lnet/fdgames/mod/HeroToCompanionTransferBridge;->reset()V
    return-void
.end method
