# tigr-compression

Decompress gzip data using the Tigr compression modules.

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

## Test

From this repository, check out any dependency repos beside it and run the release-profile test.

```sh
daomai build tests/probe.tg --path . --path ../tigr-base64 --path ../tigr-bytesutil --path ../tigr-bytesutil/bytes_utils/exports --path ../tigr-checksums --path ../tigr-checksums/checksums/exports --path ../tigr-deflate --release -o module-test
./module-test
```

On Windows use `module-test.exe` for the output and executable. Verified native hosts: windows-x64, linux-x64.

## Metadata and license

[update.json](update.json) records the release ZIP, SHA-256, public imports and dependencies.

[LICENSE-APACHE](LICENSE-APACHE), [LICENSE-MIT](LICENSE-MIT)

## API reference

`gzip_decompress(b64: str) -> str` takes standard Base64 containing one gzip member with UTF-8 text. It inflates the payload, checks the trailer CRC-32 and uncompressed size, then returns the text. Detected malformed headers, unsupported methods and corrupt payloads or trailers raise `ValueError`. Base64 decoding is permissive. Use this on input whose expanded size you can bound, because the API buffers the entire result. Binary output, concatenated gzip members and streaming are outside its scope.


## Module map

See [MODULE_MAP.md](MODULE_MAP.md) for source ownership, public API signatures and import/dependency edges.

