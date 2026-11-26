package net.fdgames.mod.forge;

/**
 * Static feature module contract inspired by Ohio's central-facade / focused-feature
 * architecture. This is not a dynamic class-loader plugin.
 */
public interface ModModule {
    String id();

    /** Initialize module services/hooks. May throw; registry isolates failures. */
    void initialize(ModContext context) throws Exception;
}
