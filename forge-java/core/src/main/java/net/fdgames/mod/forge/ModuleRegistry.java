package net.fdgames.mod.forge;

import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Explicit static registry with failure isolation and deterministic callback order. */
public final class ModuleRegistry {
    public enum State { REGISTERED, INITIALIZED, FAILED }
    private final LinkedHashMap<String, ModModule> modules = new LinkedHashMap<String, ModModule>();
    private final LinkedHashMap<String, State> states = new LinkedHashMap<String, State>();

    public synchronized boolean register(ModModule module) {
        if (module == null || module.id() == null || module.id().trim().length() == 0) return false;
        String id = module.id();
        if (modules.containsKey(id)) return false;
        modules.put(id, module);
        states.put(id, State.REGISTERED);
        return true;
    }

    public synchronized void initializeAll(ModContext context) {
        for (Map.Entry<String, ModModule> entry : modules.entrySet()) {
            String id = entry.getKey();
            if (states.get(id) != State.REGISTERED) continue;
            try {
                entry.getValue().initialize(context);
                states.put(id, State.INITIALIZED);
                if (context != null) context.log(id, "initialized");
            } catch (Throwable error) {
                states.put(id, State.FAILED);
                report(context, id, "initialization failed; module isolated", error);
            }
        }
    }

    public void onNewGame(ModContext context) { dispatch(context, "new-game", new Callback() { public void call(ModModule m, ModContext c) throws Exception { m.onNewGame(c); }}); }
    public void beforeSave(ModContext context) { dispatch(context, "before-save", new Callback() { public void call(ModModule m, ModContext c) throws Exception { m.beforeSave(c); }}); }
    public void afterLoad(ModContext context) { dispatch(context, "after-load", new Callback() { public void call(ModModule m, ModContext c) throws Exception { m.afterLoad(c); }}); }
    public void onLevelLoaded(ModContext context) { dispatch(context, "level-loaded", new Callback() { public void call(ModModule m, ModContext c) throws Exception { m.onLevelLoaded(c); }}); }
    public void onFrame(final ModContext context, final float deltaSeconds) { dispatch(context, "frame", new Callback() { public void call(ModModule m, ModContext c) throws Exception { m.onFrame(c, deltaSeconds); }}); }

    private synchronized void dispatch(ModContext context, String event, Callback callback) {
        for (Map.Entry<String, ModModule> entry : modules.entrySet()) {
            String id = entry.getKey();
            if (states.get(id) != State.INITIALIZED) continue;
            try { callback.call(entry.getValue(), context); }
            catch (Throwable error) { report(context, id, event + " callback failed; isolated", error); }
        }
    }

    private static void report(ModContext context, String id, String message, Throwable error) {
        if (context != null) context.error(id, message, error);
    }

    private interface Callback { void call(ModModule module, ModContext context) throws Exception; }
    public synchronized State state(String id) { return states.get(id); }
    public synchronized List<String> moduleIds() { return Collections.unmodifiableList(new ArrayList<String>(modules.keySet())); }
    public synchronized int initializedCount() { int n=0; for (State s: states.values()) if (s==State.INITIALIZED) n++; return n; }
}
