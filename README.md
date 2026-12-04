# BLAKE2b digests and streaming hashes

Unkeyed sequential BLAKE2b with caller-selected digest widths from 1 to 64 bytes and incremental BLAKE2b-256 and BLAKE2b-512.

The `blake2s256` function hashes a byte slice with unkeyed RFC 7693 BLAKE2s-256.

## Modules

- [blake2](src/blake2.spec.mkt) · [implementation](src/blake2.mkt)

## Use with Kamotsu

This [Makoto](https://github.com/soramitsu/makoto) source library uses the package name `blake2`. With a matching Kamotsu toolchain on your path, run these commands from a directory for sibling checkouts.

```sh
git clone https://github.com/soramitsu/makoto-blake2.git blake2
kamotsu --package blake2 check
kamotsu --package blake2 test
```

A sibling application can import the package from its `Kamotsu.toml`.

```toml
[dependencies]
blake2 = { path = "../blake2" }
```

## License

[Apache License 2.0](LICENSE).


`blake2::update` appends a byte range to a BLAKE2b-256 stream. It preserves the pending final block when an update ends on a 128-byte boundary. Invalid ranges and counter overflow leave the stream unchanged. The 16 MiB comparison checks the per-byte and range APIs against Python's BLAKE2b implementation and measures each checked binary invocation using child process CPU time.

```sh
python3 conformance/compare.py --kamotsu /path/to/kamotsu
```

The 512-bit stream also supports 16-byte BLAKE2b personalization and bounded range updates for the PLONK verification-key binding.

Use `start_personal` for a 32-byte digest with a 16-byte BLAKE2b personalization, then append data with `update` and read the digest with `finish`.
