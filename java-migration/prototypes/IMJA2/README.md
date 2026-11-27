# IM-JA2 Shared State Adapter Prototype

**Research/test prototype only. NOT a game patch and NOT installable.**

Demonstrates a Java helper operating on the existing `ItemStatusManager.owners` map and existing nested `ItemRecord` references, without introducing a second owner map or InstanceId counter.

Helpers mirror current source behavior for clear, move and swap slot-record operations. The helper expects an already-resolved owner token and must be called under the existing synchronized Manager facade if integrated. Diagnostic logging and owner resolution remain outside this helper.

`stubs/` exists only to compile/run standalone tests. It is not a production replacement.

Validation: Java 8 source/target compile and `ItemManagerSharedStateAdapterTest` passed 11 checks. No DEX conversion, Smali assembly, APK build, installation or runtime test was performed.
