# Smali Bridge Change Record

This directory contains mandatory design notes for the rare case where a Java migration requires a minimal Smali integration hook.

## Required contents for each bridge change
Create one Markdown file per bridge/hook and record:

1. **Target baseline:** exact APK/source archive and SHA-256.
2. **Smali file and method:** exact class, method descriptor and insertion point.
3. **Purpose:** why a Smali bridge is unavoidable.
4. **Java target:** fully qualified Java class and method signature.
5. **Arguments/result:** register/parameter mapping and return behavior.
6. **Scope proof:** explain why the Smali change contains no gameplay/business logic, state machine or calculations.
7. **Risk and lifecycle:** threading, nullability, initialization, disposal and failure behavior.
8. **Validation:** static checks, assembler/build status and device test status. Never claim a test that was not run.

## Approval gate
A pull request that modifies an existing Smali file must include:
- the literal marker `[SMALI-BRIDGE-APPROVED]` in its description;
- a bridge note under this directory;
- no newly added Smali class.

New classes and all functional logic belong in Java.
