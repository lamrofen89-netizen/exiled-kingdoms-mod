.class public Lnet/fdgames/mod/GroundLootCapacityGuard;
.super Ljava/lang/Object;
.source "GroundLootCapacityGuard.java"

.method public static canDropAtPlayer()Z
    .locals 10
    invoke-static {}, Lnet/fdgames/GameLevel/GameLevel;->h()Lnet/fdgames/GameEntities/Final/Player;
    move-result-object v0
    if-eqz v0, :capacity_allow
    iget v1, v0, Lnet/fdgames/GameEntities/MapObject;->x:I
    iget v2, v0, Lnet/fdgames/GameEntities/MapObject;->y:I
    invoke-static {}, Lnet/fdgames/GameLevel/GameLevelData;->t()Ljava/util/ArrayList;
    move-result-object v3
    if-eqz v3, :capacity_allow
    const/4 v4, 0x0
    const/4 v9, 0x0
    invoke-virtual {v3}, Ljava/util/ArrayList;->size()I
    move-result v5
    :loot_loop
    if-ge v4, v5, :capacity_allow
    invoke-virtual {v3, v4}, Ljava/util/ArrayList;->get(I)Ljava/lang/Object;
    move-result-object v6
    check-cast v6, Lnet/fdgames/GameEntities/Final/Loot;
    if-eqz v6, :next_loot
    iget-boolean v7, v6, Lnet/fdgames/GameEntities/GameObject;->destroy:Z
    if-nez v7, :next_loot
    iget v7, v6, Lnet/fdgames/GameEntities/MapObject;->x:I
    add-int/lit8 v7, v7, -0x20
    sub-int/2addr v7, v1
    invoke-static {v7}, Ljava/lang/Math;->abs(I)I
    move-result v7
    const/16 v8, 0x24
    if-ge v7, v8, :next_loot
    iget v7, v6, Lnet/fdgames/GameEntities/MapObject;->y:I
    add-int/lit8 v7, v7, -0x20
    sub-int/2addr v7, v2
    invoke-static {v7}, Ljava/lang/Math;->abs(I)I
    move-result v7
    if-ge v7, v8, :next_loot
    invoke-virtual {v6}, Lnet/fdgames/GameEntities/Final/Loot;->h()Lnet/fdgames/GameEntities/Helpers/Items;
    move-result-object v7
    if-eqz v7, :next_loot
    const/4 v8, 0x0
    :slot_loop
    const/16 v0, 0x14
    if-ge v8, v0, :next_loot
    invoke-virtual {v7, v8}, Lnet/fdgames/GameEntities/Helpers/Items;->d(I)I
    move-result v0
    if-eqz v0, :slot_empty
    add-int/lit8 v9, v9, 0x1
    const/16 v0, 0x14
    if-lt v9, v0, :slot_empty
    const/4 v0, 0x0
    return v0
    :slot_empty
    add-int/lit8 v8, v8, 0x1
    goto :slot_loop
    :next_loot
    add-int/lit8 v4, v4, 0x1
    goto :loot_loop
    :capacity_allow
    const/4 v0, 0x1
    return v0
.end method
