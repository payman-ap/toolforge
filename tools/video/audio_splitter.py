#!/usr/bin/env python3

"""
Convert MP4 videos to MP3 audio files.

Features:
- Converts all MP4 files in a folder to MP3
- Saves MP3 files into a separate output folder
- Uses filename as TITLE metadata by default
- Optional metadata overwrite via CONFIG
- Optional bitrate selection:
    - "same"  -> keep source audio bitrate if possible
    - "128k" -> fixed bitrate
    - "192k"
    - "320k"
    etc.

Requirements:
    pip install mutagen

Also requires FFmpeg installed on system.

Linux:
    sudo apt install ffmpeg

Windows:
    https://ffmpeg.org/download.html
"""

import os
import subprocess
from mutagen.easyid3 import EasyID3

# =========================================================
# CONFIG
# =========================================================

CONFIG = {

    # Folder containing MP4 files
    "SOURCE_FOLDER": r"/media/karateka/96041554041538A7/Lenovo_files/Media/Music/toConvert/",

    # Output folder for MP3 files
    "OUTPUT_FOLDER": "mp3_output",

    # -----------------------------------------------------
    # AUDIO QUALITY
    # -----------------------------------------------------

    # Options:
    # "same"  -> keep source bitrate if possible
    # "128k"
    # "192k"
    # "256k"
    # "320k"

    "BITRATE": "128k",

    # -----------------------------------------------------
    # OPTIONAL METADATA
    # Leave None to keep empty/default
    # -----------------------------------------------------

    # If title is None:
    # filename will be used automatically

    "title": None,
    "artist": "A Jewel in the castle",
    "album": "A Jewel in the castle",
    "albumartist": None,
    "genre": None,
    "date": None,
    "tracknumber": None,
    "COVER_IMAGE": None,
}

# =========================================================
# HELPERS
# =========================================================

def clean_title(filename):

    title = os.path.splitext(filename)[0]

    title = title.replace("__", " ")
    title = title.replace("_", " ")

    return title.strip()

# =========================================================
# VALIDATE
# =========================================================

SOURCE_FOLDER = CONFIG["SOURCE_FOLDER"]

if not os.path.exists(SOURCE_FOLDER):

    print(f"\nERROR: Folder not found:\n{SOURCE_FOLDER}\n")
    exit()

OUTPUT_FOLDER = os.path.join(
    SOURCE_FOLDER,
    CONFIG["OUTPUT_FOLDER"]
)

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# =========================================================
# CHECK FFMPEG
# =========================================================

try:
    subprocess.run(
        ["ffmpeg", "-version"]
        # stdout=subprocess.DEVNULL,
        # stderr=subprocess.DEVNULL
    )

except FileNotFoundError:

    print("\nERROR: ffmpeg is not installed.\n")
    exit()

# =========================================================
# PROCESS FILES
# =========================================================

processed = 0
total_files = len([
    f for f in os.listdir(SOURCE_FOLDER)
    if f.lower().endswith(".mp4")
])

current_index = 0

for file in os.listdir(SOURCE_FOLDER):

    if not file.lower().endswith(".mp4"):
        continue

    input_path = os.path.join(SOURCE_FOLDER, file)

    base_name = os.path.splitext(file)[0]

    output_filename = f"{base_name}.mp3"

    output_path = os.path.join(
        OUTPUT_FOLDER,
        output_filename
    )

    # print(f"\nConverting: {file}")
    current_index += 1
    print(
        f"\n[{current_index}/{total_files}] "
        f"Converting: {file}"
    )

    # -----------------------------------------------------
    # FFMPEG COMMAND
    # -----------------------------------------------------

    bitrate = CONFIG["BITRATE"]

    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        input_path,
        "-vn",
    ]

    # Keep source bitrate if requested
    if bitrate == "same":

        cmd += [
            "-q:a", "0"
        ]

    else:

        cmd += [
            "-b:a", bitrate
        ]

    cmd.append(output_path)

    # -----------------------------------------------------
    # RUN FFMPEG
    # -----------------------------------------------------

    result = subprocess.run(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    if result.returncode != 0:

        print(f"[FAILED] {file}")
        continue

    # -----------------------------------------------------
    # WRITE METADATA
    # -----------------------------------------------------

    try:

        audio = EasyID3(output_path)

    except Exception:

        print(f"[WARNING] Could not write metadata: {file}")
        continue

    # -----------------------------------------------------
    # TITLE
    # -----------------------------------------------------

    title = CONFIG["title"]

    if title is None:
        title = clean_title(file)

    audio["title"] = str(title)

    # -----------------------------------------------------
    # OPTIONAL FIELDS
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

    print(f"[OK] Saved: {output_filename}")

    processed += 1

# =========================================================
# DONE
# =========================================================

print("\nFinished.")
print(f"Processed: {processed}")
print(f"Output folder: {OUTPUT_FOLDER}")

