# gzip verification

Use [RFC 1952](https://www.rfc-editor.org/rfc/rfc1952.html) for wrapper syntax and independently generated [zlib](https://zlib.net/manual.html) streams for payload parity. This source preview was tested with tigr-deflate commit `5eec543`. The owned fixture tests seven valid streams, 12 malformed gzip cases, four invalid UTF-8 cases and exact output caps. The binary path rejects bytes after the last member, including zero padding accepted by some readers. Streaming and compression remain outside this API.
