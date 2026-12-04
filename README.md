# BLAKE2b digests and streaming hashes

Unkeyed sequential BLAKE2b with caller-selected digest widths from 1 to 64 bytes and incremental BLAKE2b-256 and BLAKE2b-512.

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
