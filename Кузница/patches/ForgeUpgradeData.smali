.class public final Lnet/fdgames/mod/ForgeUpgradeData;
.super Ljava/lang/Object;
.source "ForgeUpgradeData.java"

.field public static final STATUS_KEY:Ljava/lang/String; = "FORGE_UPGRADE_LEVEL"

.method private constructor <init>()V
    .locals 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method

# Read-only lookup. Does not create an InstanceId or ItemRecord.
# Returns 0 when the slot is empty, unsupported, or has no upgrade status.
.method public static getLevel(Ljava/lang/Object;II)I
    .locals 5

    if-eqz p0, :get_level_zero
    if-lez p2, :get_level_zero

    invoke-static {p2}, Lnet/fdgames/mod/ItemStatusManager;->isEquipmentItem(I)Z
    move-result v0
    if-eqz v0, :get_level_zero

    invoke-static {p2}, Lnet/fdgames/mod/ItemStatusManager;->shouldSkipInstanceId(I)Z
    move-result v0
    if-nez v0, :get_level_zero

    invoke-static {p0, p1, p2}, Lnet/fdgames/mod/ItemStatusManager;->getInstanceIdIfExists(Ljava/lang/Object;II)J
    move-result-wide v0
    const-wide/16 v2, 0x0
    cmp-long v4, v0, v2
    if-lez v4, :get_level_zero

    const-string v4, "FORGE_UPGRADE_LEVEL"
    invoke-static {p0, p1, p2, v4}, Lnet/fdgames/mod/ItemStatusManager;->getStatusValue(Ljava/lang/Object;IILjava/lang/String;)J
    move-result-wide v0
    long-to-int v0, v0

    if-gez v0, :get_level_check_max
    const/4 v0, 0x0
    return v0

    :get_level_check_max
    const/4 v1, 0x6
    if-le v0, v1, :get_level_return
    move v0, v1

    :get_level_return
    return v0

    :get_level_zero
    const/4 v0, 0x0
    return v0
.end method

# Persist a level on the exact owner/slot/itemId record.
# Returns false for invalid owner/item/level or when no InstanceId can be obtained.
.method public static setLevel(Ljava/lang/Object;III)Z
    .locals 8

    if-eqz p0, :set_level_false
    if-lez p2, :set_level_false
    if-ltz p3, :set_level_false
    const/4 v0, 0x6
    if-gt p3, v0, :set_level_false

    invoke-static {p2}, Lnet/fdgames/mod/ItemStatusManager;->isEquipmentItem(I)Z
    move-result v0
    if-eqz v0, :set_level_false

    invoke-static {p2}, Lnet/fdgames/mod/ItemStatusManager;->shouldSkipInstanceId(I)Z
    move-result v0
    if-nez v0, :set_level_false

    invoke-static {p0, p1, p2}, Lnet/fdgames/mod/ItemStatusManager;->getInstanceId(Ljava/lang/Object;II)J
    move-result-wide v4
    const-wide/16 v6, 0x0
    cmp-long v0, v4, v6
    if-lez v0, :set_level_false

    move-object v0, p0
    move v1, p1
    move v2, p2
    const-string v3, "FORGE_UPGRADE_LEVEL"
    int-to-long v4, p3
    const-wide/16 v6, 0x0
    invoke-static/range {v0 .. v7}, Lnet/fdgames/mod/ItemStatusManager;->setStatus(Ljava/lang/Object;IILjava/lang/String;JJ)V

    const/4 v0, 0x1
    return v0

    :set_level_false
    const/4 v0, 0x0
    return v0
.end method

.method public static clearLevel(Ljava/lang/Object;II)V
    .locals 1

    if-eqz p0, :clear_level_done
    if-lez p2, :clear_level_done

    invoke-static {p2}, Lnet/fdgames/mod/ItemStatusManager;->isEquipmentItem(I)Z
    move-result v0
    if-eqz v0, :clear_level_done

    const-string v0, "FORGE_UPGRADE_LEVEL"
    invoke-static {p0, p1, p2, v0}, Lnet/fdgames/mod/ItemStatusManager;->removeStatus(Ljava/lang/Object;IILjava/lang/String;)V

    :clear_level_done
    return-void
.end method
