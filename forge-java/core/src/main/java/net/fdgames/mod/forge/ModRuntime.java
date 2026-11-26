package net.fdgames.mod.forge;

/** Single process-wide runtime. Modules are statically registered, never discovered dynamically. */
public final class ModRuntime {
    private static final ModRuntime INSTANCE = new ModRuntime();
    private final ModuleRegistry registry = new ModuleRegistry();
    private ModContext context;
    private boolean initialized;

    private ModRuntime() {}
    public static ModRuntime instance() { return INSTANCE; }

    public synchronized boolean register(ModModule module) {
        if (initialized) return false;
        return registry.register(module);
    }

    public synchronized void initialize(ModContext suppliedContext) {
        if (initialized) return;
        context = suppliedContext;
        initialized = true;
        registry.initializeAll(context);
    }

    public synchronized boolean isInitialized() { return initialized; }
    public ModuleRegistry registry() { return registry; }
    public void onNewGame() { registry.onNewGame(context); }
    public void beforeSave() { registry.beforeSave(context); }
    public void afterLoad() { registry.afterLoad(context); }
    public void onLevelLoaded() { registry.onLevelLoaded(context); }
    public void onFrame(float deltaSeconds) { if (deltaSeconds >= 0f) registry.onFrame(context, deltaSeconds); }
}
