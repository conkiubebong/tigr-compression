# tigr-compression

zlib (RFC 1950) and gzip (RFC 1952) for Tigr on top of [tigr-deflate](https://github.com/conkiubebong/tigr-deflate): streaming encoders and decoders for network use, CRC-32, Adler-32 and ISIZE checks, preset dictionaries, concatenated gzip members and an output cap on every decoder.

## Capabilities

- `zlib_decoder(max_output)`, `gzip_decoder(max_output, multi)`: feed chunks as they arrive, receive the bytes each chunk completes. Header, window size, trailer checksums and sizes are verified. `finish()` reports truncation. The cap counts output across all gzip members.
- `zlib_encoder(level)`, `gzip_encoder(level)`: feed chunks, `flush(2)` for a sync flush, `finish()` for the trailer. gzip headers can carry a name, comment, modification time and OS code. zlib supports a preset dictionary on both sides.
- One-shot functions with the 0.1.x signatures: `zlib_compress_bytes`, `zlib_decompress_bytes`, `gzip_compress_bytes`, `gzip_decompress_bytes`, `gzip_decompress` (Base64 gzip to validated UTF-8), plus `zlib_compress_level` and `gzip_compress_level` for levels 0 to 9.
- `crc32_range` and `adler32_range` (import `compression_checks`): checksum a slice of a buffer without copying, about 500 MB/s (CRC-32, four bytes per step) and 1 GB/s (Adler-32, one reduction per 5552 bytes) on the benchmark machine.

Distribution `tigr-compression` exposes `compression` (one-shot API and gzip), `compression_stream` (streaming classes), `compression_zlib` and `compression_checks`.

## Install

```sh
daomai install tigr-bytesutil-0.1.5
daomai install tigr-base64-0.1.5
daomai install tigr-deflate-0.2.0
daomai install tigr-compression
```

## Streaming decode

```tigr
from compression_stream import gzip_decoder
from compression import gzip_compress_bytes

packed: list[int] = gzip_compress_bytes([84, 105, 103, 114])
decoder = gzip_decoder(1000000, True)    # at most 1,000,000 output bytes in total, read concatenated members
out: list[int] = []
for byte in packed:                      # any chunking works
    out.extend(decoder.feed([byte]))
decoder.finish()                         # ValueError if the input stopped inside a member
assert out == [84, 105, 103, 114] and decoder.finished()
```

Any malformed input raises `ValueError` and leaves the decoder failed. Exceeding the cap raises before the extra bytes are produced.

## Streaming encode

```tigr
from compression_stream import zlib_encoder, zlib_decoder

enc = zlib_encoder(6)
wire: list[int] = enc.feed([1, 2, 3, 4] * 50)
wire.extend(enc.flush(2))                # sync flush: the receiver can decode everything fed so far
wire.extend(enc.feed([5, 6, 7, 8]))
wire.extend(enc.finish())

dec = zlib_decoder(10000)
assert len(dec.feed(wire)) == 204
dec.finish()
```

## One-shot

```tigr
from compression import gzip_compress_bytes, gzip_decompress_bytes, zlib_compress_bytes, zlib_decompress_bytes

raw: list[int] = [0, 84, 105, 103, 114, 255]
assert gzip_decompress_bytes(gzip_compress_bytes(raw), len(raw)) == raw
assert zlib_decompress_bytes(zlib_compress_bytes(raw), len(raw)) == raw
```

## Design

- The streaming classes are the implementation; the one-shot functions are thin wrappers, so both paths run the same checks.
- Framing is a small state machine (header, DEFLATE body, trailer, next member). A header cut by the end of a chunk is buffered (at most 1 MiB), the DEFLATE body is handed to `tigr_deflate.Inflater`, and the bytes after its last block become the trailer.
- Checksums are computed on each output chunk as it is produced, so a corrupt stream is detected at its trailer without a second pass over the data.
- Checksum code lives in this module (`compression_checks`) rather than in `tigr-checksums`: that module reduces modulo 65521 for every byte of Adler-32 and walks lists with copies; the range versions here do neither. `tigr-checksums` is no longer a dependency.
- The decoder is strict: trailing bytes after a zlib stream or after the last gzip member are an error in the one-shot API (`unused()` returns them in the streaming API for protocols that continue after the stream).

## Measured

Native `--release` build, Windows x64, gzip level 6, including CRC-32: 3.2 to 4.8 MB/s compressing and 13 to 14 MB/s decompressing on 120 to 300 KB inputs, with output sizes within 0.03 percent of zlib's (English text 200 KB: 72,936 bytes for 72,920 raw DEFLATE bytes plus an 18-byte gzip frame). Raw DEFLATE comparisons with zlib and Go are in the tigr-deflate README.

## Test

```sh
powershell -NoProfile -ExecutionPolicy Bypass -File tests/run_tests.ps1 -Daomai <path to daomai> [-Differential] [-Rust]
```

Needs sibling checkouts of `tigr-deflate`, `tigr-base64` and `tigr-bytesutil`. The default run builds and runs `tests/test_compression.tg` (known gzip and zlib streams, every truncation, magic, method, flag, CRC, ISIZE and Adler damage, FEXTRA and FHCRC members, multiple members, chunked encoders and decoders, flush, dictionaries, a 5 MB zero bomb against its cap, header window limits) and `tests/probe.tg`. `-Differential` uses the Go reference from `../tigr-deflate/tests/reference`: Go's zlib and gzip files at levels 0 to 9 for 34 corpus files decode with the one-shot decoders and, at level 6, with chunk sizes 1, 13, 4096 and 70000 (680 files); Go decodes 272 Tigr zlib and gzip files at levels 0, 1, 6 and 9 and reads back the gzip name, comment, mtime and OS field. `-Rust` repeats both directions against the C zlib library. Last run: all passed. Targets run: windows-x64 natively, linux-x64 (cross-built, run under WSL Debian) for `test_compression.tg`.

## Changes in 0.2.0

No exported name was removed. Behavior changes:

- `zlib_compress_bytes` and `gzip_compress_bytes` now compress at zlib level 6 with dynamic Huffman blocks. The zlib header is `78 9C` instead of `78 01`; output bytes are different and usually much smaller.
- `zlib_decompress_bytes` accepts any valid stream of at least six bytes (was eight); the rest of its contract is unchanged.
- `gzip_decompress_bytes` and `zlib_decompress_bytes` check bytes only once and report the same `ValueError` conditions. The error messages of header problems are the same as before.
- `tigr-checksums` is no longer a dependency.

## Origin

Framing follows RFC 1950 and RFC 1952. The level-dependent zlib header flags, gzip XFL values and the 5552-byte Adler-32 reduction interval follow zlib (zlib 1.4, https://github.com/madler/zlib, license in `LICENSE-UPSTREAM`). Go's `compress/gzip` and `compress/zlib`, and the C zlib through `flate2`, are used only as test oracles.

See [MODULE_MAP.md](MODULE_MAP.md) for the public API and import edges.

[LICENSE-APACHE](LICENSE-APACHE), [LICENSE-MIT](LICENSE-MIT), [LICENSE-UPSTREAM](LICENSE-UPSTREAM)
