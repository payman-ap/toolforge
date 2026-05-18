from pathlib import Path

# =========================================================
# TOOLFORGE CATEGORY STRUCTURE GENERATOR
#
# Run this script from:
# toolforge/scripts/generators/
#
# Example:
# python category_structure_generator.py
#
# After generation you can delete this script.
# =========================================================

ROOT_DIR = Path(__file__).resolve().parents[2]

STRUCTURE = {
    "tools": {
        "text": [
            "markdown_generator.py",
            "text_cleaner.py",
            "batch_rename.py",
            "json_yaml_converter.py",
        ],

        "audio": [
            "mp3_metadata_editor.py",
            "audio_resampler.py",
            "audio_separator.py",
            "audio_converter.py",
            "volume_normalizer.py",
            "silence_remover.py",
        ],

        "video": [
            "change_video_speed.py",
            "extract_audio.py",
            "trim_video.py",
            "merge_videos.py",
            "video_converter.py",
            "subtitle_burner.py",
        ],

        "image": [
            "resize_images.py",
            "compress_images.py",
            "convert_image_format.py",
            "watermark_images.py",
            "remove_background.py",
        ],

        "email": [
            "bulk_email_sender.py",
            "email_template_builder.py",
            "attachment_handler.py",
            "email_cleaner.py",
        ],

        "utils": [
            "file_helpers.py",
            "path_utils.py",
            "logging_setup.py",
            "config_loader.py",
            "ffmpeg_helpers.py",
        ],

        "cli": [
            "main.py",
            "commands.py",
        ],
    },

    "configs": [
        "default.yaml",
        "example.yaml",
    ],

    "tests": [
        "test_audio.py",
        "test_video.py",
        "test_text.py",
        "test_image.py",
    ],
}


PY_TEMPLATE = '''"""
{title}

Description:
TODO

Usage:
python {filename}
"""

from pathlib import Path


def main():
    print("TODO: implement")


if __name__ == "__main__":
    main()
'''


README_TEMPLATE = """# {name}

Tools related to **{name}**.

## Scripts
"""


def create_file(path: Path, content=""):
    if not path.exists():
        path.write_text(content, encoding="utf-8")
        print(f"📄 Created file -> {path.relative_to(ROOT_DIR)}")


def create_python_file(path: Path):
    title = path.stem.replace("_", " ").title()

    content = PY_TEMPLATE.format(
        title=title,
        filename=path.name
    )

    create_file(path, content)


def create_readme(folder: Path):
    readme = folder / "README.md"

    if readme.exists():
        return

    content = README_TEMPLATE.format(name=folder.name)

    py_files = sorted([
        p for p in folder.glob("*.py")
        if p.name != "__init__.py"
    ])

    for file in py_files:
        content += f"- `{file.name}`\n"

    create_file(readme, content)


def create_structure():
    print("\n🚀 Creating category structure...\n")

    for base, content in STRUCTURE.items():
        base_path = ROOT_DIR / base
        base_path.mkdir(parents=True, exist_ok=True)

        # tools section
        if isinstance(content, dict):

            for category, files in content.items():
                category_path = base_path / category
                category_path.mkdir(parents=True, exist_ok=True)

                print(f"\n📁 {category_path.relative_to(ROOT_DIR)}")

                # __init__.py
                create_file(category_path / "__init__.py")

                # example scripts
                for file in files:
                    file_path = category_path / file

                    if file.endswith(".py"):
                        create_python_file(file_path)
                    else:
                        create_file(file_path)

                create_readme(category_path)

        # regular folders
        elif isinstance(content, list):

            print(f"\n📁 {base_path.relative_to(ROOT_DIR)}")

            for file in content:
                file_path = base_path / file

                if file.endswith(".py"):
                    create_python_file(file_path)
                else:
                    create_file(file_path)

            create_readme(base_path)

    print("\n✅ Structure generation complete.\n")


if __name__ == "__main__":
    create_structure()