"""Check the pinned source inputs and retained outputs of an extracted study."""
from hashlib import sha256
from pathlib import Path


def verify(root):
    total = 0
    seen = set()
    for line in (root/"SHA256SUMS").read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ",1)
        path = root/name
        if not path.resolve().is_relative_to(root) or path.is_symlink() or name in seen:
            raise ValueError(f"Unexpected path {name}")
        seen.add(name)
        if sha256(path.read_bytes()).hexdigest()!=expected:
            raise ValueError(f"Changed file {name}")
        total += 1
    if not total:
        raise ValueError("Empty manifest")
    print("Matched",total,"file hashes")


if __name__=="__main__":
    verify(Path(__file__).resolve().parent)
