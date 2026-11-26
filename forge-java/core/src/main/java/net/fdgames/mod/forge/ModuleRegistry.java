package net.fdgames.mod.forge;

import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Static module registry. Initialization order is registration order.
 * A failing module is marked FAILED, logged and does not prevent later modules.
 */
public final class ModuleRegistry {
    public enum State { REGISTERED, INITIALIZED, FAILED }

    private final LinkedHashMap<String, ModModule> modules = new LinkedHashMap<String, ModModule>();
    private final LinkedHashMap<String, State> states = new LinkedHashMap<String, State>();

    public synchronized boolean register(ModModule module) {
        if (module == null || module.id() == null || module.id().trim().length() == 0) {
            return false;
        }
        String id = module.id();
        if (modules.containsKey(id)) {
            return false;
        }
        modules.put(id, module);
        states.put(id, State.REGISTERED);
        return true;
    }

    public synchronized void initializeAll(ModContext context) {
        for (Map.Entry<String, ModModule> entry : modules.entrySet()) {
            String id = entry.getKey();
            if (states.get(id) != State.REGISTERED) {
                continue;
            }
            try {
                entry.getValue().initialize(context);
                states.put(id, State.INITIALIZED);
                if (context != null) {
                    context.log(id, "initialized");
                }
            } catch (Throwable error) {
                states.put(id, State.FAILED);
                if (context != null) {
                    context.error(id, "initialization failed; module isolated", error);
                }
            }
        }
    }

    public synchronized State state(String id) {
        return states.get(id);
    }

    public synchronized List<String> moduleIds() {
        return Collections.unmodifiableList(new ArrayList<String>(modules.keySet()));
    }

    public synchronized int initializedCount() {
        int count = 0;
        for (State state : states.values()) {
            if (state == State.INITIALIZED) {
                count++;
            }
        }
        return count;
    }
}
