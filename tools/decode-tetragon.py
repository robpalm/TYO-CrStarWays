#!/usr/bin/env python3
"""Decode the two Tetragon layers used by the preserved Star Ways HUNK.

The loader uses a backwards LSB-first bitstream followed by marker $25 RLE.
This is a reviewed recipe for this exact input, not a generic format detector.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct

ORIGINAL_SHA = "cced72df445286951ee5ccfd585367dc2523067fc543b6ffa0b2f27b123eed7b"
STAGE1_SHA = "1d35f0dac0bcf4cbe9f7015a14a012d775a7c85da709c463f408b0fc1cd419d4"
PAYLOAD_SHA = "222d5391197c451fb408f8d3398ba6694702ff55f0b610350b2701c03f2eca0c"
LOAD = 0x20000
ENTRY = 0x28000

def sha(data):
    return hashlib.sha256(data).hexdigest()

def unpack_backwards(data, size):
    if not 0 < size <= 0x60000 or len(data) % 4:
        raise ValueError("invalid input or output size")
    cursor = len(data)
    pos = size
    result = bytearray(size)

    def word():
        nonlocal cursor
        cursor -= 4
        if cursor < 0:
            raise ValueError("truncated bitstream")
        return struct.unpack_from(">I", data, cursor)[0]

    buffer = word()

    def bit():
        nonlocal buffer
        carry = buffer & 1
        buffer >>= 1
        if not buffer:
            value = word()
            carry = value & 1
            buffer = (value >> 1) | 0x80000000
        return carry

    def bits(count):
        value = 0
        for _ in range(count):
            value = (value << 1) | bit()
        return value

    while pos:
        distance = None
        if not bit():
            if not bit():
                count = bits(3) + 1
            else:
                count, distance = 2, bits(8)
        else:
            kind = bits(2)
            if kind == 3:
                count = bits(7) + 9
            elif kind == 2:
                count, distance = bits(8) + 5, bits(8)
            else:
                count, distance = kind + 3, bits(8)
        if count > pos:
            raise ValueError("output underflow")
        for _ in range(count):
            pos -= 1
            if distance is None:
                result[pos] = bits(8)
            elif not 0 < distance < size-pos:
                raise ValueError("invalid back-reference")
            else:
                result[pos] = result[pos+distance]
    if cursor:
        raise ValueError("unused input words")
    return bytes(result)

def unpack_rle(data, size):
    if not 0 <= size <= 0x60000:
        raise ValueError("invalid output size")
    pos = 0
    result = bytearray()
    while pos < len(data):
        value = data[pos]
        pos += 1
        count = 1
        if value == 0x25:
            if pos == len(data):
                raise ValueError("truncated RLE escape")
            n = data[pos]
            pos += 1
            if n:
                if pos == len(data):
                    raise ValueError("truncated RLE run")
                value = data[pos]
                pos += 1
                count = n + 3
        if len(result) + count > size:
            raise ValueError("RLE output overflow")
        result.extend(bytes([value])*count)
    if len(result) != size:
        raise ValueError("unexpected RLE output length")
    return bytes(result)

def decode(original):
    if sha(original) != ORIGINAL_SHA:
        raise ValueError("unsupported original SHA-256")
    stage1 = unpack_backwards(original[0x120:0x3b90], 0x6cc1)
    if sha(stage1) != STAGE1_SHA:
        raise ValueError("unexpected first layer")
    payload = unpack_rle(stage1, 0x60000)
    if sha(payload) != PAYLOAD_SHA:
        raise ValueError("unexpected second layer")
    return stage1, payload

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    args = parser.parse_args()
    root = args.repo.resolve()
    # Read the original path from project metadata; never modify it.
    meta = json.loads((root / "demo.json").read_text())
    source = (root / meta["original"]["path"]).resolve()
    if source.parent != (root / "original").resolve():
        raise ValueError("original must be directly under original/")
    first, payload = decode(source.read_bytes())
    directory = root / "analysis/generated/tetragon"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "stage1.raw").write_bytes(first)
    (directory / "payload.raw").write_bytes(payload)
    report = {"loader": "TETRAGON", "original_sha256": ORIGINAL_SHA,
              "stage1": {"size": len(first), "sha256": sha(first)},
              "payload": {"size": len(payload), "sha256": sha(payload),
                          "load_address": LOAD, "entry": ENTRY}}
    (directory / "report.json").write_text(json.dumps(report, indent=2)+"\n")
    print(f"Decoded {len(first)} -> {len(payload)} bytes; entry ${ENTRY:06x}")

if __name__ == "__main__":
    main()
