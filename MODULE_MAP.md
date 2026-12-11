# Module map

## Capabilities

Install `tigr-compression` with `daomai install tigr-compression`. Public import `compression` is implemented by `compression.tg`. The gzip API uses `base64`, `crc32`, `deflate` and `deflate_encoder`. Its zlib exports come from `compression_zlib.tg`, which uses `adler32`, `deflate` and `deflate_encoder`. DEFLATE's legacy API also uses the `hexcodec` dependency. [README examples](README.md#import)

| Capability | API | Verified targets |
| --- | --- | --- |
| Encode deterministic gzip and zlib byte streams | `gzip_compress_bytes`, `zlib_compress_bytes` | Windows x64, glibc Linux x64 |
| Decode one bounded zlib stream with the advertised window and Adler-32 | `zlib_decompress_bytes` | Windows x64, glibc Linux x64 |
| Binary gzip members, aggregate output cap and CRC/ISIZE validation | `gzip_decompress_bytes` | Windows x64, glibc Linux x64 |
| Base64 gzip to validated UTF-8 text | `gzip_decompress` | Windows x64, glibc Linux x64 |

The generated snapshot below predates the binary APIs and the removal of the direct hex conversion dependency.

- Distribution/import identifiers: `compression`

## Source ownership

- `compression.tg`

## Public API

- `compression.tg` — `gzip_decompress(b64: str)`

## Dependencies

- `compression.tg` → `base64`
- `compression.tg` → `crc32`
- `compression.tg` → `deflate`
- `compression.tg` → `hexcodec`
