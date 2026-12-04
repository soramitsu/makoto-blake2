"""Recompute full BLAKE2s-256 digests using the Rust crate linked by the IVM."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
LENGTHS=(0,1,3,31,32,63,64,65,127,128,129,511,1001)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blake2-rlib",type=Path,required=True)
    parser.add_argument("--kamotsu",type=Path,required=True)
    a=parser.parse_args()
    lib=a.blake2_rlib.resolve(strict=True)
    with tempfile.TemporaryDirectory() as work:
        tmp=Path(work)
        source=tmp/"reference.rs"
        source.write_text("""//! Produce BLAKE2s-256 public known answers.
use blake2::{Blake2s256,Digest};
fn main(){
    for n in std::env::args().skip(1).map(|s|s.parse::<usize>().unwrap()){
        let m: Vec<_> = (0..n).map(|i|(73*i+(i>>3)+1)as u8).collect();
        for b in Blake2s256::digest(&m){print!("{b:02x}");}println!();
    }
}
""")
        oracle=tmp/"oracle"
        subprocess.run(["rustc","--edition=2024","-L",f"dependency={lib.parent}",
                        "--extern",f"blake2={lib}",source,"-o",oracle],check=True)
        answers=subprocess.check_output([oracle,*map(str,LENGTHS)],text=True).splitlines()
        pkg=tmp/"blake2"
        (pkg/"src").mkdir(parents=True)
        for path in (ROOT/"Kamotsu.toml",*sorted((ROOT/"src").glob("*.mkt"))):
            (pkg/path.relative_to(ROOT)).write_bytes(path.read_bytes())
        with (pkg/"src/blake2.mkt").open("a") as f:
            for n,answer in zip(LENGTHS,answers,strict=True):
                if n:
                    init=f"let mut input=[0u8;{n}];let mut i:usize=0;while i<{n} decreases {n}-i {{input[i]=(73*i+i/8+1) as% u8;i+=1;}}"
                else:
                    init='let input=b"";'
                f.write(f"\n#[test]\nfn rust_blake2s_{n}(){{\n{init}\nlet got=blake2s256(&input);\nassert got=={list(bytes.fromhex(answer))};\n}}\n")
        subprocess.run([a.kamotsu,"--package",pkg,"test","--native"],check=True)
    print(f"Both Makoto engines matched all {len(LENGTHS)} complete Rust BLAKE2s-256 digests.")

if __name__=="__main__":
    main()
