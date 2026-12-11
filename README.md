# tigr-compression

Decompress gzip data using the Tigr compression modules.

## Capabilities

- Decode gzip binary data and concatenate the output of consecutive members in order.
- Handle gzip extra fields, original filenames, comments and header CRCs while checking member trailers.
- Enforce an explicit aggregate output byte cap. The Base64-to-text entry point additionally validates UTF-8.

Distribution `tigr-compression` exposes import `compression`. The runtime uses `tigr-base64`, `tigr-checksums` and `tigr-deflate`, with `tigr-bytesutil` used through DEFLATE. Interpreter and native builds are tested on Windows x64 and glibc Linux x64. Multi-member and bounded binary decoding are source previews and require the matching `tigr-deflate` checkout with `inflate_source` and `inflate_at`.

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
assert gzip_decompress_bytes(packed, 4) == [84, 105, 103, 114]
```

## Test

From this repository, check out any dependency repos beside it and run the release-profile test.

```sh
daomai build tests/probe.tg --path . --path ../tigr-base64 --path ../tigr-bytesutil --path ../tigr-bytesutil/bytes_utils/exports --path ../tigr-checksums --path ../tigr-checksums/checksums/exports --path ../tigr-deflate --release -o module-test
./module-test
```

On Windows use `module-test.exe` for the output and executable. Use `python3 tests/reference_gzip.py REFERENCE.txt` to generate the extended fixture with system zlib. Build `tests/gzip_members.tg` with the same paths and run the native executable with `REFERENCE.txt`.

## Metadata and license

[update.json](update.json) records the release ZIP, SHA-256, public imports and dependencies.

[LICENSE-APACHE](LICENSE-APACHE), [LICENSE-MIT](LICENSE-MIT)

## API reference

- `gzip_decompress_bytes(data: list[int], max_output: int) -> list[int]` validates and inflates each RFC 1952 member in order. It raises `ValueError` for malformed members, reserved flags, incorrect header or trailer checksums, trailing non-member bytes, or an exceeded output cap.
- `gzip_decompress(b64: str) -> str` retains permissive standard-Base64 input and decodes the concatenated output as strict UTF-8. Use it with a known expansion bound. The binary API takes an explicit cap.

Both APIs buffer output in memory. The binary API counts decoded bytes across every member, including data decoded before a later member. See [RFC 1952](https://www.rfc-editor.org/rfc/rfc1952.html).


## Module map

See [MODULE_MAP.md](MODULE_MAP.md) for source ownership, public API signatures and import/dependency edges.

