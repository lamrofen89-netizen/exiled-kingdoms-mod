package net.fdgames.mod.forge;

/** Minimal platform-neutral context supplied to statically registered modules. */
public interface ModContext {
    void log(String moduleId, String message);

    void error(String moduleId, String message, Throwable error);
}
