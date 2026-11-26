package net.fdgames.mod.forge;

/** Thin public facade intended for verified game-side bridge call sites. */
public final class ModHooks {
    private ModHooks() {}
    public static boolean registerModule(ModModule module) { return ModRuntime.instance().register(module); }
    public static void initialize(ModContext context) { ModRuntime.instance().initialize(context); }
    public static void onNewGame() { ModRuntime.instance().onNewGame(); }
    public static void beforeSave() { ModRuntime.instance().beforeSave(); }
    public static void afterLoad() { ModRuntime.instance().afterLoad(); }
    public static void onLevelLoaded() { ModRuntime.instance().onLevelLoaded(); }
    public static void onFrame(float deltaSeconds) { ModRuntime.instance().onFrame(deltaSeconds); }
}
