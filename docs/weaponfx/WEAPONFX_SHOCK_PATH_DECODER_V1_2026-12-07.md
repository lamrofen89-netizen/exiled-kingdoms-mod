# WeaponFX Shock Path Decoder v1 candidate — 2026-12-07

## Candidate

- ZIP: `WeaponFX_ShockPathDecoder_v1_candidate.zip`
- SHA-256: `f359c3a804cf2cfacb181ba82d87e0279c1cc15da6111cdd8c452afae006c6cb`
- Adds only `WeaponFXShockPathDecoder.smali` and README.
- Source baseline: `EK ENB 3.0_src.zip`, SHA-256 `37e5844d25085453ac8f2b08943079177e0dd57fbc86d0ce6b61e59cf368b45b`.

## API

- `load(String resourcePath, int rows, int columns): byte[]`
  - Uses verified `Gdx.files.internal(String)` and `FileHandle.readBytes()`.
  - Validates WFXP magic/version, expected grid, 140x140 dimensions, frame count and reserved bytes.
  - Caches successfully loaded byte arrays by resource path.
- `getFrameRecord(byte[] data, int frameIndex, int frameCount): byte[]`
  - Scans frame records and returns one encoded frame record.
  - Returned bytes begin with uint16 big-endian path count, followed by uint8 node count and x,y byte pairs for each path.

## Validation

- Reopened the WFXP candidate archive and independently parsed all 57 files / 5,169 frames. All declared frame records end exactly at file end; no truncation/trailing bytes.
- Verified Gdx/FileHandle method descriptors against the current Smali source archive.
- Static Smali checks: all branch labels resolve; explicit registers remain v0..v12 with `.locals 13` in the frame parser and v0..v8 with `.locals 9` in the loader.
- Candidate ZIP CRC PASS.

## Limits

- Isolated decoder only; it is not wired into Shock Runtime.
- `getFrameRecord` checks bounds/truncation but does not validate every coordinate or graph edge at runtime. Python asset audit validates the supplied WFXP data.
- No Smali assembler, Apktool/DEX build, APK installation, or device test was performed.
- Preserve Fire, Cold, existing WFXM cache and accepted v3.11 detached Shock bursts.
