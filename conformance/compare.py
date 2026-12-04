"""Check both streaming APIs on the same 16 MiB input and measure their CPU time."""
import argparse
import hashlib
import os
from pathlib import Path
import resource
import statistics
import subprocess

HERE = Path(__file__).resolve().parent


def process_cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kamotsu", required=True, type=Path)
    parser.add_argument("--runs", type=int, default=5)
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("runs must be positive")
    subprocess.run([args.kamotsu.resolve(), "--package", HERE, "build"], check=True)
    binary = HERE / "target/debug/blake2_stream_check"
    block = bytes((17 * i + i // 128) % 256 for i in range(32768))
    reference = hashlib.blake2b(digest_size=32)
    for _ in range(512):
        reference.update(block)
    samples = [[], []]
    for run in range(args.runs):
        for mode in (run % 2, 1 - run % 2):
            before = process_cpu()
            completed = subprocess.run([binary], input=bytes([mode]), capture_output=True,
                                       env={**os.environ, "PATH": ""}, check=True)
            samples[mode].append(process_cpu() - before)
            assert bytes(map(int, completed.stdout.split())) == reference.digest()
    print("16 MiB BLAKE2b-256", reference.hexdigest())
    for name, times in zip(("push", "range update"), samples):
        print(f"{name}: {statistics.median(times):.4f} median CPU seconds ({len(times)} runs)")


if __name__ == "__main__":
    main()
