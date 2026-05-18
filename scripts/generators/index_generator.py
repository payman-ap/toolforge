from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
OUTPUT_FILE = ROOT_DIR / "INDEX.md"


def make_link(path: Path):
    return f"[[{path.with_suffix('').as_posix()}]]"


def scan():
    structure = {}

    for file in ROOT_DIR.rglob("*.md"):
        if file.name == "INDEX.md":
            continue

        rel = file.relative_to(ROOT_DIR)
        folder = str(rel.parent)

        structure.setdefault(folder, []).append(file)

    return structure


def build(structure):
    lines = ["# INDEX\n"]

    for folder in sorted(structure.keys()):
        title = "Root" if folder == "." else folder
        lines.append(f"\n## {title}\n")

        for file in sorted(structure[folder]):
            lines.append(f"- {make_link(file)}")

    return "\n".join(lines)


def main():
    structure = scan()
    OUTPUT_FILE.write_text(build(structure), encoding="utf-8")
    print(f"✅ INDEX generated at {OUTPUT_FILE}")


if __name__ == "__main__":
    main()