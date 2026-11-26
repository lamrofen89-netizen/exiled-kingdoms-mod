package net.fdgames.mod.forge;

/** Static feature module contract inspired by Ohio's central-facade architecture. */
public interface ModModule {
    String id();
    void initialize(ModContext context) throws Exception;

    default void onNewGame(ModContext context) throws Exception {}
    default void beforeSave(ModContext context) throws Exception {}
    default void afterLoad(ModContext context) throws Exception {}
    default void onLevelLoaded(ModContext context) throws Exception {}
    default void onFrame(ModContext context, float deltaSeconds) throws Exception {}
}
