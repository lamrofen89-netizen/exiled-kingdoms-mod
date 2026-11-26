package net.fdgames.mod.forge;

public final class ModuleRegistryTest {
    private static final class TestContext implements ModContext {
        int errors;
        int logs;
        @Override public void log(String moduleId, String message) { logs++; }
        @Override public void error(String moduleId, String message, Throwable error) { errors++; }
    }

    private static final class TestModule implements ModModule {
        private final String id;
        private final boolean fail;
        int initCalls;
        TestModule(String id, boolean fail) { this.id = id; this.fail = fail; }
        @Override public String id() { return id; }
        @Override public void initialize(ModContext context) throws Exception {
            initCalls++;
            if (fail) throw new IllegalStateException("expected test failure");
        }
    }

    public static void main(String[] args) {
        ModuleRegistry registry = new ModuleRegistry();
        TestContext context = new TestContext();
        TestModule broken = new TestModule("broken", true);
        TestModule healthy = new TestModule("healthy", false);

        require(registry.register(broken), "register broken");
        require(registry.register(healthy), "register healthy");
        require(!registry.register(healthy), "duplicate registration");
        registry.initializeAll(context);

        require(registry.state("broken") == ModuleRegistry.State.FAILED, "broken state");
        require(registry.state("healthy") == ModuleRegistry.State.INITIALIZED, "healthy state");
        require(healthy.initCalls == 1, "healthy initialized despite prior failure");
        require(context.errors == 1, "failure logged");
        require(context.logs == 1, "success logged");
        require(registry.initializedCount() == 1, "count");
        System.out.println("ModuleRegistryTest: PASS");
    }

    private static void require(boolean condition, String label) {
        if (!condition) throw new AssertionError(label);
    }
}
