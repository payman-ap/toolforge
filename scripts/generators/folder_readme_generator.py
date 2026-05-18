from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]


def create_readme(folder: Path):
    readme = folder / "README.md"

    if readme.exists():
        return

    content = f"# {folder.name}\n\nAuto-generated folder index.\n\n"

    subfolders = [p for p in folder.iterdir() if p.is_dir()]
    files = [p for p in folder.iterdir() if p.suffix == ".md" and p.name != "README.md"]

    if subfolders:
        content += "\n## Subfolders\n"
        for f in sorted(subfolders):
            content += f"- [[{f.relative_to(ROOT_DIR).as_posix()}]]\n"

    if files:
        content += "\n## Files\n"
        for f in sorted(files):
            content += f"- [[{f.relative_to(ROOT_DIR).with_suffix('').as_posix()}]]\n"

    readme.write_text(content, encoding="utf-8")
    print(f"➕ README created: {folder}")


def main():
    for folder in ROOT_DIR.rglob("*"):
        if folder.is_dir():
            if ".git" in folder.parts:
                continue
            create_readme(folder)


if __name__ == "__main__":
    main()