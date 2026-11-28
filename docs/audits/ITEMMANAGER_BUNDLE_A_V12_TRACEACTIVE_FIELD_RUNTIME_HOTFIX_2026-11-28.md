# ItemManager Bundle A v12 runtime crash hotfix — 2026-11-28

## User runtime report
After applying integrated Bundle A v12, APK assembled successfully and launched. Crash occurs during transition to a new location, at save/capture:

```
java.lang.NoSuchFieldError: No field traceActive of type Z in class Lnet/fdgames/mod/ItemManagerPersistence$CaptureWork;
 at ItemManagerPersistence.captureWorkCore(ItemManagerPersistence.java:30)
 at ItemStatusManager.captureItemManagerPersistenceWork
 at ItemManagerPersistence.capture
 at ItemManagerSaveBridge.beforeSave
 at Serializer.d
```

## Root cause confirmed against patch archive
`ItemManagerPersistence.smali` writes and reads `CaptureWork.traceActive:Z`, but the v12 nested DTO file `ItemManagerPersistence$CaptureWork.smali` declared only:
- `data:Lnet/fdgames/mod/ItemManagerPersistence$Data;`
- `candidates:Ljava/util/ArrayList;`
- `ownerTokens:Ljava/util/ArrayList;`

The missing boolean field causes runtime NoSuchFieldError. The location transition itself is not implicated; it triggers save/capture.

## Hotfix
Archive: `ItemManager_BundleA_v12_traceActive_FIELD_FIX_20261128.zip`
SHA-256: `271514739a5cb27bd40afb47ed9baea3ab0ae0edbc76e74ec017ca109eb85186`

Changed file only:
`smali/net/fdgames/mod/ItemManagerPersistence$CaptureWork.smali`

Added:
```smali
.field public traceActive:Z
```

The hotfix is intended for the already-applied Bundle A v12. Replace this one Smali file, rebuild, then repeat location-transition/save and persistence capture. ZIP CRC PASS. Cross-check against Persistence found all four referenced CaptureWork fields declared. No APK build/runtime verification of the hotfix has yet been performed.

## Process correction
The v12 static gate did not cross-check field declarations against all field references for transient nested DTO classes. Add a field-reference/declaration consistency check for all changed/new classes before future patch candidates are handed to the user. Static register/label checks alone are insufficient.

## Status
Root cause confirmed; one-file hotfix prepared. Pending user rebuild and runtime confirmation.
