# tigr-compression

Streaming gzip (RFC 1952) and zlib (RFC 1950) compression and decompression for Tigr. Verifies Adler-32 and CRC-32 checksums on decode, enforces an output cap against decompression bombs. Runs on Windows x64 and Linux x64.

## Install

```
daomai install tigr-compression
```

## Quick start

```tigr
from compression import gzip_compress_bytes, gzip_decompress_bytes

data: list[int] = [72, 101, 108, 108, 111]   # b"Hello"
compressed: list[int] = gzip_compress_bytes(data)
restored: list[int] = gzip_decompress_bytes(compressed, 1048576)
```

## API

### `gzip_compress_bytes(data: list[int]) -> list[int]`
Encode a byte list as one deterministic RFC 1952 gzip member at compression level 6.

### `gzip_compress_level(data: list[int], level: int) -> list[int]`
Encode a byte list as a gzip member at level 0 to 9 (-1 means 6).

### `gzip_decompress_bytes(data: list[int], max_output: int) -> list[int]`
Decode all members of a gzip stream with an aggregate output cap. Raises `ValueError` for invalid input or if `max_output` is exceeded.

### `gzip_decompress(b64: str) -> str`
Decode a Base64-encoded gzip file and return validated UTF-8 text. Raises `ValueError` for bad gzip or invalid UTF-8.

### `GzipEncoder`
Streaming gzip encoder. Use `gzip_encoder(level)` to create. Call `feed(chunk) -> list[int]` for each input chunk and `finish() -> list[int]` to end the stream.

### `GzipDecoder`
Streaming gzip decoder. Use `gzip_decoder(max_output, strict)` to create. Call `feed(chunk) -> list[int]` and `finish()`.

### `ZlibEncoder`
Streaming zlib encoder. Use `zlib_encoder(level)` to create. Same `feed` / `finish` interface.

### `ZlibDecoder`
Streaming zlib decoder. Use `zlib_decoder(max_output)` to create. Same `feed` / `finish` interface.

## Platform support

| Platform | Status |
|----------|--------|
| Windows x64 | ✅ |
| Linux x64 | ✅ |
| Android ARM64 | ❌ |

## License
MIT or Apache-2.0 — see LICENSE files.
