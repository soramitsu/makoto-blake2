"""Compare BLAKE2b-256 descriptor personalization to the production Rust digest."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
LENGTHS = [0, 1, 7, 16, 31, 32, 127, 128, 129, 255, 256, 257, 1001]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kamotsu", type=Path, required=True)
    parser.add_argument("--plonk-rlib", type=Path, required=True)
    args = parser.parse_args()
    artifact = args.plonk_rlib.resolve(strict=True)
    tool = args.kamotsu.resolve(strict=True)
    with tempfile.TemporaryDirectory() as temporary:
        tmp = Path(temporary)
        oracle = tmp / "oracle"
        source = tmp / "oracle.rs"
        source.write_text("""//! Emit the canonical PIPA-R descriptor digest for standard test messages.
fn main() {
    for n in std::env::args().skip(1).map(|v| v.parse::<usize>().unwrap()) {
        let bytes: Vec<_> = (0..n).map(|i| (i * 31 + (i >> 4)) as u8).collect();
        for b in iroha_plonk::cs::descriptor_v2::descriptor_digest_v2(&bytes) {
            print!("{b:02x}");
        }
        println!();
    }
}
""")
        subprocess.run(["rustc", "--edition=2024", "-L", f"dependency={artifact.parent}",
                        "--extern", f"iroha_plonk={artifact}", source, "-o", oracle], check=True)
        results = subprocess.check_output([oracle, *map(str, LENGTHS)], text=True).splitlines()
        assert len(results) == len(LENGTHS)
        pkg = tmp / "personal256"
        (pkg / "src").mkdir(parents=True)
        (pkg / "Kamotsu.toml").write_text((ROOT / "Kamotsu.toml").read_text())
        for model in (ROOT / "src").iterdir():
            (pkg / "src" / model.name).write_bytes(model.read_bytes())
        main = pkg / "src/blake2.mkt"
        with main.open("a") as out:
            for n, expected in zip(LENGTHS, results):
                out.write(f"""
#[test]
fn rust_descriptor_digest_{n}() {{
    let domain: [u8; 16] = {list(b'PIPA-v2-CircDesc')};
    let mut data = [0u8; {n + 2}];
    let mut i: usize = 0;
    while i < {n}
        decreases {n} - i
    {{
        data[i+1] = (i * 31 + i/16) as% u8;
        i += 1;
    }}
    let mut s = start_personal(&domain);
    let split: usize = {n // 3 + 1};
    let a = update(&mut s, &data, 1, split);
    let b = update(&mut s, &data, split, {n+1});
    let digest = finish(&s);
    let want: [u8; 32] = {list(bytes.fromhex(expected))};
    assert a && b && digest == want;
}}
""")
        subprocess.run([tool, "--package", pkg, "test", "--native"], check=True)
    print(f"Checked both Makoto engines against {len(results)} Rust descriptor digests.")


if __name__ == "__main__":
    main()
