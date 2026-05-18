import subprocess
import json
import os
from typing import List


def get_metadata(video_path: str) -> dict:
    """
    Extract video/audio metadata using ffprobe.
    """
    cmd = [
        "ffprobe",
        "-v", "error",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        video_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(result.stdout)

    meta = {
        "duration_sec": float(data["format"]["duration"]),
        "video": {},
        "audio": {}
    }

    for stream in data["streams"]:
        if stream["codec_type"] == "video":
            meta["video"] = {
                "codec": stream.get("codec_name"),
                "width": stream.get("width"),
                "height": stream.get("height"),
                "fps": eval(stream.get("r_frame_rate", "0")),
                "pixel_format": stream.get("pix_fmt")
            }
        elif stream["codec_type"] == "audio":
            meta["audio"] = {
                "codec": stream.get("codec_name"),
                "sample_rate": int(stream.get("sample_rate", 0)),
                "channels": stream.get("channels")
            }

    return meta


def split_video(
    video_path: str,
    split_points: List[float],
    output_dir: str,
    reencode: bool = False
):
    """
    Split video at exact timestamps.
    split_points example: [0, 60, 120, 158.4]
    """

    os.makedirs(output_dir, exist_ok=True)

    for i in range(len(split_points) - 1):
        start = split_points[i]
        end = split_points[i + 1]
        output_file = os.path.join(output_dir, f"part_{i+1:02d}.mp4")

        cmd = ["ffmpeg", "-y", "-ss", str(start), "-to", str(end), "-i", video_path]

        if reencode:
            cmd += [
                "-c:v", "libx264",
                "-preset", "fast",
                "-pix_fmt", "yuv420p",
                "-profile:v", "high",
                "-level", "4.2",
                "-movflags", "+faststart",
                "-c:a", "aac",
                "-b:a", "128k"
            ]
        else:
            # Fast, lossless split (keyframe-accurate)
            cmd += ["-c", "copy"]

        cmd.append(output_file)

        subprocess.run(cmd, check=True)

        print(f"Saved: {output_file}")


if __name__ == "__main__":
    VIDEO_PATH = "faster.mp4"
    OUTPUT_DIR = ".\splits"

    # Example: Instagram 60s stories for a 2:38 video
    SPLITS = [0, 60, 120, 158]

    metadata = get_metadata(VIDEO_PATH)
    print("Metadata:")
    for k, v in metadata.items():
        print(f"{k}: {v}")

    split_video(
        video_path=VIDEO_PATH,
        split_points=SPLITS,
        output_dir=OUTPUT_DIR,
        reencode=False  # set True if Instagram has playback issues
    )
