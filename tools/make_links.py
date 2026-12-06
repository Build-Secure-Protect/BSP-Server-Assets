"""Write ASSET-LINKS.md: the public GitHub address of every asset in this repo, by folder.

Run it after adding or changing assets, then commit and push:

    python3 tools/make_links.py

The addresses only work once the files are pushed to GitHub (branch main).
"""
import struct
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
RAW = "https://raw.githubusercontent.com/Build-Secure-Protect/BSP-Server-Assets/main/"
SKIP_DIRS = {".git", "tools"}
PX = 256                     # pixels per block the pictures are made at
SKIP_FILES = {"ASSET-LINKS.md", "LICENSE", ".gitattributes", ".gitignore", ".DS_Store", "README.md"}


def size(p):
    """Width x height of a PNG, JPEG or GIF, read from its header."""
    b = p.read_bytes()[:64 * 1024]
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", b[16:24])
    if b[:6] in (b"GIF87a", b"GIF89a"):
        return struct.unpack("<HH", b[6:10])
    if b[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(b):
            if b[i] != 0xFF:
                i += 1
                continue
            m, ln = b[i + 1], struct.unpack(">H", b[i + 2:i + 4])[0]
            if m in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return w, h
            i += 2 + ln
    return None


def main():
    groups = {}
    for p in sorted(ROOT.rglob("*")):
        rel = p.relative_to(ROOT)
        if not p.is_file() or rel.parts[0] in SKIP_DIRS or p.name in SKIP_FILES or p.name.startswith("."):
            continue
        folder = str(rel.parent) if rel.parent != Path(".") else "Other"
        groups.setdefault(folder, []).append(rel)
    out = ["# BSP Server Assets: links", "",
           "Public addresses of every asset in this repo, for the server's panels, tutorials and anything else that loads a picture from the web. Blocks is the sign size each picture is made for, at 256 px per block.",
           "They work once the files are pushed to GitHub. Remake this list with `python3 tools/make_links.py`.", ""]
    for folder, files in groups.items():
        out += [f"## {folder}", "", "| File | Blocks | Pixels | Address |", "|---|---|---|---|"]
        for rel in files:
            wh = size(ROOT / rel)
            dims = f"{wh[0]} x {wh[1]}" if wh else ""
            blocks = f"{wh[0] // PX} x {wh[1] // PX}" if wh and wh[0] % PX == 0 and wh[1] % PX == 0 else ""
            url = RAW + "/".join(quote(part) for part in rel.parts)
            out.append(f"| {rel.name} | {blocks} | {dims} | `{url}` |")
        out.append("")
    (ROOT / "ASSET-LINKS.md").write_text("\n".join(out))
    print(f"ASSET-LINKS.md: {sum(len(f) for f in groups.values())} files in {len(groups)} folders")


if __name__ == "__main__":
    main()
