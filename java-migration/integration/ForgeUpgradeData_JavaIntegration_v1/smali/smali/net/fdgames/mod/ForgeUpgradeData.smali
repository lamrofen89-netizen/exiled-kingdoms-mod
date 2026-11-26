.class public final Lnet/fdgames/mod/ForgeUpgradeData;
.super Ljava/lang/Object;
.source "ForgeUpgradeData.java"

.field public static final STATUS_KEY:Ljava/lang/String; = "FORGE_UPGRADE_LEVEL"

.method private constructor <init>()V
    .locals 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method public static getLevel(Ljava/lang/Object;II)I
    .locals 1
    sget-object v0, Lnet/fdgames/mod/forge/ForgeItemManagerAdapter;->INSTANCE:Lnet/fdgames/mod/forge/ForgeItemManagerAdapter;
    invoke-static {v0, p0, p1, p2}, Lnet/fdgames/mod/forge/ForgeUpgradeData;->getLevel(Lnet/fdgames/mod/forge/ForgeUpgradeData$ItemManagerAccess;Ljava/lang/Object;II)I
    move-result v0
    return v0
.end method

.method public static setLevel(Ljava/lang/Object;III)Z
    .locals 1
    sget-object v0, Lnet/fdgames/mod/forge/ForgeItemManagerAdapter;->INSTANCE:Lnet/fdgames/mod/forge/ForgeItemManagerAdapter;
    invoke-static {v0, p0, p1, p2, p3}, Lnet/fdgames/mod/forge/ForgeUpgradeData;->setLevel(Lnet/fdgames/mod/forge/ForgeUpgradeData$ItemManagerAccess;Ljava/lang/Object;III)Z
    move-result v0
    return v0
.end method

.method public static clearLevel(Ljava/lang/Object;II)V
    .locals 1
    sget-object v0, Lnet/fdgames/mod/forge/ForgeItemManagerAdapter;->INSTANCE:Lnet/fdgames/mod/forge/ForgeItemManagerAdapter;
    invoke-static {v0, p0, p1, p2}, Lnet/fdgames/mod/forge/ForgeUpgradeData;->clearLevel(Lnet/fdgames/mod/forge/ForgeUpgradeData$ItemManagerAccess;Ljava/lang/Object;II)V
    return-void
.end method

.method public static getArmorLevel(Ljava/lang/Object;III)I
    .locals 1
    sget-object v0, Lnet/fdgames/mod/forge/ForgeItemManagerAdapter;->INSTANCE:Lnet/fdgames/mod/forge/ForgeItemManagerAdapter;
    invoke-static {v0, p0, p1, p2, p3}, Lnet/fdgames/mod/forge/ForgeUpgradeData;->getArmorLevel(Lnet/fdgames/mod/forge/ForgeUpgradeData$ItemManagerAccess;Ljava/lang/Object;III)I
    move-result v0
    return v0
.end method
