#!/usr/bin/env python3
"""Verify class-descriptor parity between DEX files and an Apktool Smali ZIP.
Uses only the Python standard library; does not assemble or modify any input.
"""
import argparse
import hashlib
import re
import struct
import zipfile
from pathlib import Path


def read_uleb(data, pos):
    value = shift = 0
    while True:
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7f) << shift
        if byte < 0x80:
            return value, pos
        shift += 7
        if shift > 35:
            raise ValueError("invalid ULEB128")


def dex_classes(path):
    data = Path(path).read_bytes()
    if data[:4] != b"dex\n" or data[7] != 0:
        raise ValueError(f"Invalid DEX header: {path}")
    string_count, string_off = struct.unpack_from("<II", data, 56)
    type_count, type_off = struct.unpack_from("<II", data, 64)
    class_count, class_off = struct.unpack_from("<II", data, 96)
    strings = []
    for i in range(string_count):
        off = struct.unpack_from("<I", data, string_off + 4 * i)[0]
        _, pos = read_uleb(data, off)
        end = data.index(0, pos)
        strings.append(data[pos:end].decode("utf-8", "replace"))
    types = [strings[struct.unpack_from("<I", data, type_off + 4 * i)[0]]
             for i in range(type_count)]
    classes = [types[struct.unpack_from("<I", data, class_off + 32 * i)[0]]
               for i in range(class_count)]
    return data, classes


def smali_classes(path):
    result = set()
    pattern = re.compile(r"^\.class\s+(.*?)\s*$", re.M)
    with zipfile.ZipFile(path) as archive:
        for name in archive.namelist():
            if not name.endswith(".smali"):
                continue
            text = archive.read(name).decode("utf-8", "replace")
            match = pattern.search(text)
            if not match:
                continue
            descriptor = match.group(1).split()[-1]
            if descriptor.startswith("L") and descriptor.endswith(";"):
                if descriptor in result:
                    raise ValueError(f"Duplicate Smali descriptor: {descriptor}")
                result.add(descriptor)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smali-zip", required=True)
    parser.add_argument("--dex", required=True, nargs="+")
    args = parser.parse_args()

    dex_sets = []
    for filename in args.dex:
        data, classes = dex_classes(filename)
        digest = hashlib.sha256(data).hexdigest()
        dex_sets.append(set(classes))
        print(f"{filename}: DEX {data[4:7].decode()}, {len(classes)} classes, "
              f"{len(data)} bytes, SHA-256 {digest}")

    combined = set().union(*dex_sets)
    duplicate = set.intersection(*dex_sets) if len(dex_sets) > 1 else set()
    smali = smali_classes(args.smali_zip)
    dex_only = sorted(combined - smali)
    smali_only = sorted(smali - combined)
    print(f"DEX classes: {len(combined)}")
    print(f"Smali classes: {len(smali)}")
    print(f"Exact matches: {len(combined & smali)}")
    print(f"DEX-only: {len(dex_only)}")
    print(f"Smali-only: {len(smali_only)}")
    print(f"Duplicate across DEX files: {len(duplicate)}")
    print(f"net.fdgames.mod classes: {sum(x.startswith('Lnet/fdgames/mod/') for x in combined)}")
    if dex_only:
        print("DEX-only sample:", *dex_only[:20], sep="\n  ")
    if smali_only:
        print("Smali-only sample:", *smali_only[:20], sep="\n  ")
    if dex_only or smali_only or duplicate:
        raise SystemExit(1)
    print("PASS: exact DEX / Smali class-descriptor parity")


if __name__ == "__main__":
    main()
