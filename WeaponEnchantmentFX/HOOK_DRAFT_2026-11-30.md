# Character render hook draft (not yet integrated)

Baseline verified: `EK ENB 3.0_src(20261130-144338).zip`.

Target: `smali/net/fdgames/GameEntities/Character.smali`, method `a(Lcom/badlogic/gdx/graphics/g2d/Batch;)V`, immediately before its sole final `return-void`, after Batch color restoration.

Draft instructions:

```smali
    iget v0, p0, Lnet/fdgames/GameEntities/Character;->size:F
    invoke-virtual {p0}, Lnet/fdgames/GameEntities/MapSprite;->v()I
    move-result v1
    invoke-direct {p0}, Lnet/fdgames/GameEntities/Character;->A0()I
    move-result v2
    add-int/2addr v1, v2
    int-to-float v1, v1
    invoke-virtual {p0}, Lnet/fdgames/GameEntities/MapSprite;->w()I
    move-result v2
    int-to-float v2, v2
    iget v3, p0, Lnet/fdgames/GameEntities/MapActor;->stateRelativeTime:F
    invoke-static {p0, p1, v0, v1, v2, v3}, Lnet/fdgames/mod/weaponfx/runtime/WeaponEnchantmentFXRuntime;->draw(Lnet/fdgames/GameEntities/Character;Lcom/badlogic/gdx/graphics/g2d/Batch;FFFF)V
```

Python structural preflight on the exact baseline verified:
- Method has `.locals 14`; hook uses only v0-v3, so register index range fits.
- Exactly one final return in target method.
- `Character.size:F`, private `Character.A0()I`, `MapSprite.v()I`, `MapSprite.w()I`, and public `MapActor.stateRelativeTime:F` verified.
- Hook argument descriptor: Character + Batch + four floats; six total static arguments; matches Java bridge descriptor.

**Not integrated:** Java helper has not been converted to DEX and linked against actual game classes. Hook draft remains documentation only. Register range preflight is not a Smali assembler validation.

Anchor currently uses actor horizontal base plus `A0()` and `w()`; centered 140×140 overlay placement is a calibration hypothesis. It is not confirmed to align with weapon/hand across facings. First runtime test must check all eight facings and idle/movement.
