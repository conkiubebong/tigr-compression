"""Generate owned gzip boundary fixtures and verify valid streams against zlib."""

import base64
import gzip
from pathlib import Path
import random
import struct
import sys
import zlib


def member(data, *, level=6, strategy=zlib.Z_DEFAULT_STRATEGY, optional=False):
    encoder = zlib.compressobj(level, zlib.DEFLATED, -15, 8, strategy)
    payload = encoder.compress(data) + encoder.flush()
    header = bytes([31, 139, 8, 30 if optional else 0, 0, 0, 0, 0, 0, 255])
    if optional:
        extra = b"TG" + struct.pack("<H", 2) + b"ok"
        header += struct.pack("<H", len(extra)) + extra
        header += b"fixture.bin\0owned gzip fixture\0"
        header += struct.pack("<H", zlib.crc32(header) & 65535)
    trailer = struct.pack("<II", zlib.crc32(data), len(data))
    stream = header + payload + trailer
    assert zlib.decompress(stream, 31) == data
    return stream, len(header)


def encode(data):
    return base64.b64encode(data).decode("ascii")


def change(data, index, bits):
    return data[:index] + bytes([data[index] ^ bits]) + data[index + 1:]


def main(path):
    binary = bytes(range(256))
    stored, offset = member(binary, level=0)
    assert stored[offset] >> 1 & 3 == 0
    fixed, fixed_offset = member(b"Tigr gzip interoperability", strategy=zlib.Z_FIXED)
    assert fixed[fixed_offset] >> 1 & 3 == 1
    dynamic_data = bytes(random.Random(530).choices(range(16), weights=range(1, 17), k=8192))
    dynamic, dyn_offset = member(dynamic_data)
    assert dynamic[dyn_offset] >> 1 & 3 == 2
    optional, header_end = member(b"headers", optional=True)
    empty, _ = member(b"")
    split_utf8 = member(b"\xf0\x9f")[0] + member(b"\x90\xaf")[0]
    valid = {
        "stored": (stored, binary),
        "fixed": (fixed, b"Tigr gzip interoperability"),
        "dynamic": (dynamic, dynamic_data),
        "optional": (optional, b"headers"),
        "empty": (empty, b""),
        "members": (stored + empty + optional, binary + b"headers"),
        "split_utf8": (split_utf8, "🐯".encode()),
    }
    rows = []
    for label, (data, decoded) in valid.items():
        assert gzip.decompress(data) == decoded
        rows.append((label, encode(data), encode(decoded)))
    invalid = {
        "magic": change(fixed, 0, 1),
        "reserved": change(fixed, 3, 128),
        "method": change(fixed, 2, 1),
        "header_crc": change(optional, header_end - 2, 1),
        "size": change(fixed, len(fixed) - 4, 1),
        "second_crc": fixed + change(optional, len(optional) - 8, 1),
        "nlen": change(stored, offset + 3, 1),
        "truncated": dynamic[:-1],
        "extra": optional[:10] + b"\xff\xff" + optional[12:],
        "garbage": fixed + b"garbage",
        "file_padding": fixed + b"\0",
        "empty_input": b"",
    }
    for label, data in invalid.items():
        rows.append((label, encode(data), "!"))
    for i, invalid_utf8 in enumerate([b"\xc0\xaf", b"\xed\xa0\x80", b"\xf4\x90\x80\x80", b"\xe2\x82"]):
        rows.append((f"text{i}", encode(member(invalid_utf8)[0]), "utf8!"))
    path.write_text("".join("|".join(row) + "\n" for row in rows), encoding="ascii")
    print(f"{len(rows)} fixture rows, zlib {zlib.ZLIB_RUNTIME_VERSION}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
