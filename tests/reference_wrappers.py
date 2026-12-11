"""Generate independent zlib streams and verify gzip/zlib output with Python."""

import argparse
import gzip
import random
import struct
import zlib
from pathlib import Path


def zlib_stream(data, level=6, window=15, strategy=zlib.Z_DEFAULT_STRATEGY):
    encoder = zlib.compressobj(level, wbits=window, strategy=strategy)
    result = encoder.compress(data) + encoder.flush()
    assert zlib.decompress(result) == data
    return result


def header(cmf, flags=0):
    check = (-(cmf * 256 + flags)) % 31
    return bytes([cmf, flags + check])


def window_edge(distance, width):
    """A fixed-Huffman stream with one manually encoded distance."""
    bits = []

    def number(value, count):
        bits.extend((value >> pos) & 1 for pos in range(count))

    def code(value, count):
        bits.extend((value >> pos) & 1 for pos in reversed(range(count)))

    number(3, 3)
    for _ in range(distance):
        code(0x30 + 65, 8)
    code(1, 7)  # Length symbol 257 represents three bytes.
    if distance == 256:
        code(15, 5)
        number(63, 6)
    else:
        assert distance == 257
        code(16, 5)
        number(0, 7)
    code(0, 7)
    bits.extend([0] * (-len(bits) % 8))
    payload = bytes(sum(bits[i + j] << j for j in range(8)) for i in range(0, len(bits), 8))
    plain = b"A" * (distance + 3)
    result = header((width - 8) * 16 + 8) + payload + struct.pack(">I", zlib.adler32(plain))
    return result, plain


def make(path):
    rng = random.Random(539)
    writes = {
        "write_empty": b"",
        "write_one": b"\xff",
        "write_all": bytes(range(256)),
        "write_utf8": "Tiếng Việt 🐯".encode(),
        "write_repeat": b"hello Tigr\0" * 700,
        "write_random_65534": rng.randbytes(65534),
        "write_random_65536": rng.randbytes(65536),
        "write_larger": bytes(range(128)) * 400,
    }
    source = bytes(range(256)) * 20
    reads = {
        "read_empty": (zlib_stream(b""), b""),
        "read_stored": (zlib_stream(source, 0), source),
        "read_fixed": (zlib_stream(source, strategy=zlib.Z_FIXED), source),
        "read_dynamic": (zlib_stream(source * 4), source * 4),
        "read_window_512": (zlib_stream(source, window=9), source),
        "read_exact_window": window_edge(256, 8),
        "read_above_small_window": window_edge(257, 9),
    }
    for name, expected_type in [("read_stored", 0), ("read_fixed", 1), ("read_dynamic", 2)]:
        assert (reads[name][0][2] >> 1) & 3 == expected_type
    for data, original in reads.values():
        assert zlib.decompress(data) == original
    valid = reads["read_fixed"][0]
    dict_encoder = zlib.compressobj(zdict=b"common prefix")
    dictionary = dict_encoder.compress(b"common prefix and suffix") + dict_encoder.flush()
    invalid = {
        "short_header": valid[:1],
        "wrong_method": header(0x77) + valid[2:],
        "cinfo_8": header(0x88) + valid[2:],
        "fcheck": valid[:1] + bytes([valid[1] ^ 1]) + valid[2:],
        "dictionary": dictionary,
        "bad_deflate": valid[:2] + b"\x07" + valid[-4:],
        "bad_adler": valid[:-1] + bytes([valid[-1] ^ 1]),
        "truncated_adler": valid[:-1],
        "trailing": valid + b"\0",
        "two_zlib_streams": valid * 2,
        "distance_exceeds_window": window_edge(257, 8)[0],
    }
    rows = [(name, data.hex(), "write") for name, data in writes.items()]
    rows.extend((name, data.hex(), expected.hex()) for name, (data, expected) in reads.items())
    rows.extend((name, data.hex(), "!") for name, data in invalid.items())
    path.write_text("".join("|".join(row) + "\n" for row in rows), encoding="ascii")


def verify(path, directory):
    count = 0
    for line in path.read_text(encoding="ascii").splitlines():
        name, raw, expected = line.split("|")
        if expected != "write":
            continue
        raw = bytes.fromhex(raw)
        gz = (directory / f"{name}.gz").read_bytes()
        zl = (directory / f"{name}.zlib").read_bytes()
        assert gz[:10] == bytes([31, 139, 8, 0, 0, 0, 0, 0, 0, 255])
        assert gz[-8:] == struct.pack("<II", zlib.crc32(raw), len(raw) % 2**32)
        assert zl[:2] == b"\x78\x01" and zl[-4:] == struct.pack(">I", zlib.adler32(raw))
        assert gzip.decompress(gz) == raw
        assert gz[10:-8] == zl[2:-4]
        for data, wbits in ((gz, 31), (zl, 15)):
            decoder = zlib.decompressobj(wbits)
            assert decoder.decompress(data + b"tail") == raw
            assert decoder.eof and decoder.unused_data == b"tail"
        if name == "write_repeat":
            print(f"Repeated payload: {len(raw)} input bytes, {len(gz)} gzip bytes, {len(zl)} zlib bytes")
        count += 1
    assert count == 8
    print(f"zlib {zlib.ZLIB_RUNTIME_VERSION}: {count} gzip and zlib pairs matched, including exact wrapper boundaries")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--verify", type=Path)
    args = parser.parse_args()
    if args.verify:
        verify(args.fixture, args.verify)
    else:
        make(args.fixture)
