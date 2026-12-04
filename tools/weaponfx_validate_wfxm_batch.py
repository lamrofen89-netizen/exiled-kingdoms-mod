#!/usr/bin/env python3
"""Validate a WeaponFX WFXM batch and model UV flip mapping.

Usage:
    python weaponfx_validate_wfxm_batch.py WeaponFX_WFXM_Batch_161_A56_2026-12-04.zip

Uses only Python's standard library. This validates data and a Python model
of the frame/flip contract; it does not assemble or execute Smali.
"""
from __future__ import annotations

import json
import sys
import zipfile

CELL = 140
FRAME_BYTES = CELL * CELL // 8
HEADER_BYTES = 12


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def validate(path: str) -> None:
    with zipfile.ZipFile(path) as archive:
        bad_member = archive.testzip()
        if bad_member:
            fail(f"ZIP CRC failure: {bad_member}")

        manifest = json.loads(archive.read("reports/manifest.json"))
        entries = manifest["files"]
        errors: list[str] = []
        total_frames = 0
        total_points = 0
        transform_cases = 0
        layout_counts = {"9x11": 0, "4x5": 0}

        for entry in entries:
            name = entry["name"]
            cols, rows = map(int, entry["grid"].split("x"))
            if (cols, rows) not in ((9, 11), (4, 5)):
                errors.append(f"{name}: unsupported grid {cols}x{rows}")
                continue
            layout_counts[entry["grid"]] += 1

            member = f"assets/weaponfx/{name}.wfxm"
            try:
                data = archive.read(member)
            except KeyError:
                errors.append(f"{name}: missing {member}")
                continue

            expected_size = HEADER_BYTES + cols * rows * FRAME_BYTES
            expected_header = bytes((
                ord("W"), ord("F"), ord("X"), ord("M"),
                1, cols, rows, 140, 0, 140, 9, 0x92,
            ))
            if len(data) != expected_size or data[:HEADER_BYTES] != expected_header:
                errors.append(f"{name}: header/size mismatch")
                continue

            for frame in range(cols * rows):
                start = HEADER_BYTES + frame * FRAME_BYTES
                payload = data[start:start + FRAME_BYTES]
                points: list[tuple[int, int]] = []
                for index in range(CELL * CELL):
                    if payload[index >> 3] & (1 << (7 - (index & 7))):
                        points.append((index % CELL, index // CELL))

                if len(points) != sum(byte.bit_count() for byte in payload):
                    errors.append(f"{name} frame {frame}: bit-count mismatch")
                    continue

                for flip_x, flip_y in (
                    (False, False), (True, False),
                    (False, True), (True, True),
                ):
                    transformed = [
                        (CELL - 1 - x if flip_x else x,
                         CELL - 1 - y if flip_y else y)
                        for x, y in points
                    ]
                    if len(transformed) != len(points) or any(
                        not (0 <= x < CELL and 0 <= y < CELL)
                        for x, y in transformed
                    ):
                        errors.append(f"{name} frame {frame}: transform out of bounds")
                    transform_cases += 1

                total_points += len(points)
                total_frames += 1

        if len(entries) != 161:
            errors.append(f"manifest count is {len(entries)}, expected 161")
        if layout_counts != {"9x11": 139, "4x5": 22}:
            errors.append(f"layout counts differ: {layout_counts}")
        if errors:
            for error in errors[:50]:
                print(error)
            fail(f"{len(errors)} validation error(s)")

        print("PASS")
        print(f"Files: {len(entries)}")
        print(f"Layouts: {layout_counts}")
        print(f"Frames: {total_frames}")
        print(f"Opaque points: {total_points}")
        print(f"UV transform cases: {transform_cases}")
        print("Smali execution / DEX / APK / device validation: NOT PERFORMED")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        fail("provide exactly one WFXM batch ZIP path")
    validate(sys.argv[1])
