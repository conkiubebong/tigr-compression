# Module map

## Capabilities

Install `tigr-compression` with `daomai install tigr-compression`.

| Capability | API | Import | Verified targets |
| --- | --- | --- | --- |
| Streaming gzip decode (multi-member, output cap, CRC-32, ISIZE) | `gzip_decoder`, `GzipDecoder.feed`, `finish`, `finished`, `unused`, `total_out`, `gzip_header_length` | `compression_stream` | windows-x64, linux-x64 |
| Streaming zlib decode (window, dictionary, Adler-32) | `zlib_decoder`, `ZlibDecoder.set_dictionary`, `feed`, `finish`, `finished`, `unused`, `total_out` | `compression_stream` | windows-x64, linux-x64 |
| Streaming encoders with flush | `zlib_encoder`, `ZlibEncoder`, `gzip_encoder`, `GzipEncoder.set_header` | `compression_stream` | windows-x64, linux-x64 |
| One-shot zlib | `zlib_compress_bytes`, `zlib_compress_level`, `zlib_decompress_bytes` | `compression_zlib`, `compression` | windows-x64, linux-x64 |
| One-shot gzip | `gzip_compress_bytes`, `gzip_compress_level`, `gzip_decompress_bytes`, `gzip_decompress` | `compression` | windows-x64, linux-x64 |
| Range checksums | `crc32_range`, `adler32_range`, `CRC_TABLES` | `compression_checks` | windows-x64, linux-x64 |

## Source ownership

- `compression.tg`: gzip one-shot API, Base64 text API, re-exports of the zlib functions and streaming classes.
- `compression_stream.tg`: the four streaming classes and the gzip header parser.
- `compression_zlib.tg`: one-shot zlib API.
- `compression_checks.tg`: CRC-32 and Adler-32 over buffer ranges.

## Dependencies

- `compression.tg` -> `base64` (`tigr-base64`), `compression_stream`, `compression_zlib`
- `compression_stream.tg` -> `deflate`, `deflate_encoder` (`tigr-deflate`), `compression_checks`
- `compression_zlib.tg` -> `compression_stream`
- `tigr-bytesutil` is required at run time by `tigr-deflate` (legacy hexadecimal API).

Consumers in the ecosystem: none found in `E:\github\tigr-*` or `DaoMaiViewPhone-Tigr` imports at the time of release (the old `compression` and `compression_zlib` names are unchanged).
