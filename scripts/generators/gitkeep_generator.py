from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]


def ensure_gitkeep(folder: Path):
    if not any(folder.iterdir()):
        (folder / ".gitkeep").touch()
        print(f"📌 .gitkeep added -> {folder}")


def main():
    for folder in ROOT_DIR.rglob("*"):
        if folder.is_dir():
            if ".git" in folder.parts:
                continue
            ensure_gitkeep(folder)


if __name__ == "__main__":
    main()