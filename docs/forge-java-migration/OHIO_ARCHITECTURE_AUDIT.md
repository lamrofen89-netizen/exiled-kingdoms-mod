# Ohio mod architecture audit — 2026-11-26

## Archives inspected

| Archive | SHA-256 | Entries | Smali files | CRC |
|---|---|---:|---:|---|
| Ohio main | `f6e5a5305a356a91d99c92bd633c1d97abaf699924bc4e17b04c14c12038887c` | 5,828 | 5,523 | PASS |
| Ohio classes2 | `d15a8059ef0463b42d3d596c30013ac84f6e432d3596c7bfb430014be0957469` | 234 | 232 | PASS |
| Ohio classes3 | `96b94efed6b0a87a2a1cf7063ea4061d9a55d4511da4b1a793430da9d7d83219` | 107 | 105 | PASS |

All archives passed ZIP CRC validation. Counts and hashes are from the actual uploaded files.

## Key finding: Ohio is not a runtime plugin loader in the inspected archives

The inspected DEX split contains mod classes under `ekmp/`:
- classes2: 232 Smali classes in `ekmp/`
- classes3: 105 Smali classes in `ekmp/`

Searches for `DexClassLoader`, `PathClassLoader`, `InMemoryDexClassLoader`, `loadDex`, and mod-specific dynamic class loading did not identify an Ohio loader. The added DEXes are statically packaged classes, and the game Smali has direct calls into the mod namespace.

This distinction matters: we should emulate Ohio's **separate code namespace/DEX + central hook facade + feature modules**, not invent a dynamic loader merely because the word “module” sounds fashionable.

## Ohio patterns verified

### 1. Dedicated mod namespace and DEX
Ohio's feature classes are organized in `ekmp/` and split across classes2/classes3. Game code references them directly from the main Smali.

### 2. Central hook facade
`ekmp/Hooks.smali` contains many static hook methods. Patched game call sites invoke a central method, and the facade delegates to feature classes such as:
- `Arms`
- `Classes`
- `World`
- `Rewards`
- `Objects`
- `MP`
- `Clans`
- `Fx`
- `Plates`
- `GmHook`

This gives call sites a stable bridge rather than referencing each feature implementation directly.

### 3. Failure isolation and vanilla fallback
Many hook methods wrap feature calls in try/catch. On error they log through `ekmp/Log` and return a fallback value, often the original argument/result or a neutral value. This is a critical compatibility pattern. Hook exceptions should not casually crash the game.

### 4. Lifecycle hooks
Ohio patches verified game lifecycle points (render/frame, level initialization, game load/save, new game, skills/conversation load). Feature code receives these events through the central facade. This is static integration, not dynamic registration by a class loader.

### 5. Reflection helper
`ekmp/Ref` centralizes cached reflective field access. Reflection is used to access obfuscated/private game members. For our mod, reflection should remain an escape hatch: prefer exact source-verified Smali signatures and direct bridges where possible.

### 6. Large feature modules
Ohio's features are separated into classes rather than one monolith. Hook facade methods delegate into feature-specific classes. We should follow this organization while keeping our existing classes and state owners intact.

## Adaptation for EK ENB

### Keep
- Separate mod package and DEX split (the target packaging/build pipeline must be verified).
- Central, stable hook facade.
- Feature classes with focused responsibilities.
- Lifecycle/event entry points.
- Error isolation and fallback semantics.
- Diagnostics that identify feature/hook and exception.

### Do not copy blindly
- Ohio's reflection-heavy access.
- Ohio's direct feature call graph wholesale.
- Its storage or balance assumptions.
- Its exact package name.
- A dynamic loader that is not present in the inspected Ohio archives.

### Proposed target architecture

```
Patched game call site
        |
        v
ModHooks / ModRuntime (thin, stable facade)
        |
        v
ModuleRegistry (static module registration, lifecycle, failure isolation)
        |
        +--> ForgeModule
        +--> ItemManagerModule
        +--> CompanionModule
        +--> SchoolXPModule
        +--> DungeonModule
        +--> CameraModule
        +--> UI modules
        |
        v
Feature core (Java, no game imports where possible)
        |
        v
GameAdapter / Smali bridges (exact verified game API and ItemManager access)
```

### Migration rules

1. No feature module may create its own competing save/persistence system when an existing subsystem owns the state.
2. ItemManager remains the item identity and per-instance status authority.
3. Forge migration is behavior-preserving first.
4. Existing Smali feature implementations are migrated incrementally; no big-bang rewrite.
5. Hook facade calls must have documented fallback behavior.
6. Feature initialization is isolated: one module failure must not prevent unrelated modules from initializing.
7. No reflection for an API that can be directly verified.
8. DEX loader/packaging is not assumed; build pipeline research must prove how additional DEXes are integrated.
9. Modules are statically registered in the initial design. Dynamic discovery/loading is a future capability only if a real requirement and loader are proven.
10. Every migrated module gets parity tests, build checks and runtime test matrix.

## Current EK ENB baseline

The uploaded current archive has SHA-256:
`c71baa0ec557d1a9ce60913a56d8e7bca4aa07b0d220e8fd230d3c34ae477dc2`

ZIP integrity: PASS  
Entries: 4,976  
Smali: 4,758

It contains 109 classes under `net/fdgames/mod/`. Existing implementation is heavily distributed across direct game call sites and helper classes; no single central feature registry is present in the inspected package. The current `MyMod` class is a gameplay helper, not a general bootstrap/registry.

## Immediate implementation

- Add Java module lifecycle contract and registry.
- Keep it independent of Android, libGDX and game types.
- Register modules explicitly.
- Isolate initialization failures.
- Add a smoke test proving failure of one module does not block the next.
- Keep this scaffold separate from Forge's first behavior port.
