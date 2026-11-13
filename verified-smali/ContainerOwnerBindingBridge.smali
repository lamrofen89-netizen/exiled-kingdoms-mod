.class public final Lnet/fdgames/mod/ContainerOwnerBindingBridge;
.super Ljava/lang/Object;
.source "ContainerOwnerBindingBridge.java"

.method private constructor <init>()V
    .locals 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method private static bindIfNeeded(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V
    .locals 2
    if-eqz p0, :bind_done
    if-eqz p1, :bind_done
    if-eqz p2, :bind_done
    invoke-static {p0}, Lnet/fdgames/mod/ItemOwnerRegistry;->resolveOwner(Ljava/lang/Object;)Ljava/lang/Object;
    move-result-object v0
    instance-of v1, v0, Lnet/fdgames/mod/ItemOwnerRegistry$OwnerToken;
    if-eqz v1, :bind_apply
    check-cast v0, Lnet/fdgames/mod/ItemOwnerRegistry$OwnerToken;
    iget-object v1, v0, Lnet/fdgames/mod/ItemOwnerRegistry$OwnerToken;->ownerType:Ljava/lang/String;
    invoke-virtual {v1, p1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v1
    if-eqz v1, :bind_mismatch
    iget-object v1, v0, Lnet/fdgames/mod/ItemOwnerRegistry$OwnerToken;->ownerId:Ljava/lang/String;
    invoke-virtual {v1, p2}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v1
    if-eqz v1, :bind_mismatch
    return-void
    :bind_mismatch
    const-string v1, "CONTAINER_OWNER_BIND_MISMATCH"
    invoke-static {v1}, Lnet/fdgames/mod/ItemStatusDebugLog;->logText(Ljava/lang/String;)V
    return-void
    :bind_apply
    invoke-static {p0, p1, p2}, Lnet/fdgames/mod/ItemOwnerRegistry;->bindItems(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;
    return-void
    :bind_done
    return-void
.end method

.method public static bindMapContainer(Lnet/fdgames/GameEntities/Final/MapContainer;)V
    .locals 7
    if-eqz p0, :map_bind_done
    iget-object v0, p0, Lnet/fdgames/GameEntities/Final/MapContainer;->items:Lnet/fdgames/GameEntities/Helpers/Items;
    if-eqz v0, :map_bind_done
    invoke-static {}, Lnet/fdgames/GameWorld/GameData;->O()Lnet/fdgames/GameWorld/GameData;
    move-result-object v1
    if-eqz v1, :map_bind_done
    iget-object v2, v1, Lnet/fdgames/GameWorld/GameData;->CurrentLevel:Ljava/lang/String;
    if-eqz v2, :map_bind_done
    invoke-virtual {v2}, Ljava/lang/String;->length()I
    move-result v1
    if-lez v1, :map_bind_done
    iget v3, p0, Lnet/fdgames/GameEntities/MapObject;->x:I
    iget v4, p0, Lnet/fdgames/GameEntities/MapObject;->y:I
    new-instance v5, Ljava/lang/StringBuilder;
    invoke-direct {v5}, Ljava/lang/StringBuilder;-><init>()V
    invoke-virtual {v5, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const-string v6, ":"
    invoke-virtual {v5, v6}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v5, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    invoke-virtual {v5, v6}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v5, v4}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    invoke-virtual {v5}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v5
    const-string v1, "MAP_CONTAINER"
    invoke-static {v0, v1, v5}, Lnet/fdgames/mod/ContainerOwnerBindingBridge;->bindIfNeeded(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V
    :map_bind_done
    return-void
.end method

.method public static bindWorldContainer(Lnet/fdgames/GameWorld/WorldContainer;)V
    .locals 3
    if-eqz p0, :world_bind_done
    iget-object v0, p0, Lnet/fdgames/GameWorld/WorldContainer;->items:Lnet/fdgames/GameEntities/Helpers/Items;
    if-eqz v0, :world_bind_done
    iget-object v1, p0, Lnet/fdgames/GameWorld/WorldContainer;->id:Ljava/lang/String;
    if-eqz v1, :world_bind_done
    invoke-virtual {v1}, Ljava/lang/String;->length()I
    move-result v2
    if-lez v2, :world_bind_done
    iget-object v1, p0, Lnet/fdgames/GameWorld/WorldContainer;->id:Ljava/lang/String;
    const-string v2, "WORLD_CONTAINER"
    invoke-static {v0, v2, v1}, Lnet/fdgames/mod/ContainerOwnerBindingBridge;->bindIfNeeded(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/String;)V
    :world_bind_done
    return-void
.end method
