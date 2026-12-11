# tigr-compression

Compress and decompress gzip and zlib byte buffers in Tigr.

## Capabilities

- Encode deterministic gzip members and zlib streams from binary data using Tigr DEFLATE.
- Decode one zlib stream with explicit output and advertised-window limits and verify Adler-32.
- Decode gzip binary data and concatenate the output of consecutive members in order.
- Handle gzip extra fields, original filenames, comments and header CRCs while checking member trailers.
- Enforce an explicit aggregate output byte cap. The Base64-to-text entry point additionally validates UTF-8.

Distribution `tigr-compression` exposes import `compression`. The runtime uses `tigr-base64`, `tigr-checksums` and `tigr-deflate`, with `tigr-bytesutil` used through DEFLATE. Interpreter and native builds are tested on Windows x64 and glibc Linux x64. The binary APIs are source previews. Use a matching `tigr-deflate` checkout with `deflate_encoder` and `inflate_at_window` (verified at `c554bee`).

## Install

Run from the consumer project's directory.

```sh
daomai install tigr-base64-0.1.5
daomai install tigr-bytesutil-0.1.5
daomai install tigr-checksums-0.1.5
daomai install tigr-deflate-0.1.5
daomai install tigr-compression
```

You can also pass the ZIP URL from the [latest release](https://github.com/conkiubebong/tigr-compression/releases/latest) to `daomai install`.

## Import

Save as `app.tg` and run `daomai run app.tg`.

```tigr
from compression import gzip_decompress

print(gzip_decompress("H4sIAAAAAAACCgvJTC8CADZamrYEAAAA"))
```

This prints `Tigr`. The distribution exposes `compression.tg` as `compression`.

## Decode gzip bytes with an output cap

```tigr
from base64 import b64_decode
from compression import gzip_decompress_bytes

packed = b64_decode("H4sIAAAAAAACCgvJTC8CADZamrYEAAAA")
expected: list[int] = [84, 105, 103, 114]
assert gzip_decompress_bytes(packed, 4) == expected
```

## Encode gzip or zlib

```tigr
from compression import gzip_compress_bytes, gzip_decompress_bytes, zlib_compress_bytes, zlib_decompress_bytes

raw: list[int] = [0, 84, 105, 103, 114, 255]
gz: list[int] = gzip_compress_bytes(raw)
zl: list[int] = zlib_compress_bytes(raw)
assert gzip_decompress_bytes(gz, len(raw)) == raw
assert zlib_decompress_bytes(zl, len(raw)) == raw
```

## Test

From this repository, check out any dependency repos beside it and run the release-profile test.

```sh
daomai build tests/probe.tg --path . --path ../tigr-base64 --path ../tigr-bytesutil --path ../tigr-bytesutil/bytes_utils/exports --path ../tigr-checksums --path ../tigr-checksums/checksums/exports --path ../tigr-deflate --release -o module-test
./module-test
```

On Windows use `module-test.exe` for the output and executable. Use `python3 tests/reference_gzip.py REFERENCE.txt` to generate the extended fixture with system zlib. Build `tests/gzip_members.tg` with the same paths and run the native executable with `REFERENCE.txt`. Generate the wrapper fixture using `python3 tests/reference_wrappers.py WRAPPERS.txt`. Build `tests/wrapper_cases.tg` with the same paths and run it from an empty output directory with the absolute fixture path. Run `python3 tests/reference_wrappers.py WRAPPERS.txt --verify OUTPUT_DIR` for independent decoding and trailer checks.

## Metadata and license

[update.json](update.json) records the release ZIP, SHA-256, public imports and dependencies.

[LICENSE-APACHE](LICENSE-APACHE), [LICENSE-MIT](LICENSE-MIT)

## API reference

- `gzip_decompress_bytes(data: list[int], max_output: int) -> list[int]` validates and inflates each RFC 1952 member in order. It raises `ValueError` for malformed members, reserved flags, incorrect header or trailer checksums, trailing non-member bytes, or an exceeded output cap.
- `gzip_decompress(b64: str) -> str` retains permissive standard-Base64 input and decodes the concatenated output as strict UTF-8. Use it with a known expansion bound. The binary API takes an explicit cap.
- `gzip_compress_bytes(data: list[int]) -> list[int]` writes one deterministic member with a zero timestamp and minimal header.
- `zlib_compress_bytes(data: list[int]) -> list[int]` writes one dictionary-free zlib stream with an Adler-32 trailer.
- `zlib_decompress_bytes(data: list[int], max_output: int) -> list[int]` verifies one exact stream and raises `ValueError` for malformed data, trailing bytes, preset dictionaries or exceeded limits.

The APIs buffer input and output in memory. The gzip byte limit counts output across all members. See [RFC 1950](https://www.rfc-editor.org/rfc/rfc1950.html) and [RFC 1952](https://www.rfc-editor.org/rfc/rfc1952.html).


## Module map

See [MODULE_MAP.md](MODULE_MAP.md) for source ownership, public API signatures and import/dependency edges.

