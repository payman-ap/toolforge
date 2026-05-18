#!/usr/bin/env python3

"""
Assign MP3 filenames to TITLE metadata.

Example:
    01__Darvish.MP3
becomes:
    TITLE = "01__Darvish"

Features:
- Uses filename as TITLE tag
- Copies processed files into a new folder
- Optional metadata overwrite from CONFIG
- Keeps original files untouched

Install:
    pip install mutagen
"""

import os
import shutil
import re

from mutagen.easyid3 import EasyID3
from mutagen.id3 import ID3, ID3NoHeaderError

# =========================================================
# CONFIG
# =========================================================

CONFIG = {

    # Source folder containing MP3 files
    "SOURCE_FOLDER": r"/media/karateka/ToshibaE/Music/Nahid/Nahid - Raz/",

    # Output folder
    "OUTPUT_FOLDER": "renamed_tracks",

    # -----------------------------------------------------
    # OPTIONAL METADATA OVERWRITE
    # Use None to keep existing metadata
    # -----------------------------------------------------

    "artist": None,
    "album": None,
    "albumartist": None,
    "genre": None,
    "date": None,
    "tracknumber": None,
}

# =========================================================
# HELPERS
# =========================================================

def clean_title(filename):
    """
    Convert filename into title.
    Removes extension only.
    """

    title = os.path.splitext(filename)[0]

    # Optional cleanup:
    title = title.replace("__", " ")
    title = title.replace("_", " ")

    return title.strip()

# =========================================================
# VALIDATE SOURCE
# =========================================================

SOURCE_FOLDER = CONFIG["SOURCE_FOLDER"]

if not os.path.exists(SOURCE_FOLDER):
    print(f"\nERROR: Folder does not exist:\n{SOURCE_FOLDER}\n")
    exit()

OUTPUT_FOLDER = os.path.join(
    SOURCE_FOLDER,
    CONFIG["OUTPUT_FOLDER"]
)

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# =========================================================
# PROCESS FILES
# =========================================================

processed = 0

for file in os.listdir(SOURCE_FOLDER):

    if not file.lower().endswith(".mp3"):
        continue

    source_path = os.path.join(SOURCE_FOLDER, file)

    # -----------------------------------------------------
    # COPY FILE FIRST
    # -----------------------------------------------------

    destination_path = os.path.join(OUTPUT_FOLDER, file)

    shutil.copy2(source_path, destination_path)

    # -----------------------------------------------------
    # LOAD OR CREATE ID3 TAGS
    # -----------------------------------------------------

    try:
        audio = EasyID3(destination_path)

    except ID3NoHeaderError:

        # Create ID3 tag if missing
        audio = ID3()
        audio.save(destination_path)

        audio = EasyID3(destination_path)

    # -----------------------------------------------------
    # SET TITLE FROM FILENAME
    # -----------------------------------------------------

    title = clean_title(file)

    audio["title"] = title

    # -----------------------------------------------------
    # OPTIONAL OVERWRITE FIELDS
    # -----------------------------------------------------

    metadata_fields = [
        "artist",
        "album",
        "albumartist",
        "genre",
        "date",
        "tracknumber"
    ]

    for field in metadata_fields:

        value = CONFIG.get(field)

        if value is not None:
            audio[field] = str(value)

    # -----------------------------------------------------
    # SAVE
    # -----------------------------------------------------

    audio.save()

    print(f"[OK] {file} -> TITLE = {title}")

    processed += 1

# =========================================================
# DONE
# =========================================================

print("\nFinished.")
print(f"Processed: {processed}")
print(f"Output folder: {OUTPUT_FOLDER}")