"""Generate a synthetic audiovisual fixture for local clipping tests."""

import argparse
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


def generate(output, seconds=2):
    with TemporaryDirectory(prefix=".fixture-", dir=output.parent) as directory:
        staged = Path(directory) / "fixture.mp4"
        subprocess.run(
            [
                "ffmpeg", "-nostdin", "-n", "-v", "error",
                "-f", "lavfi", "-i", "testsrc2=size=320x240:rate=30",
                "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000",
                "-t", str(seconds), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-c:a", "aac", str(staged),
            ],
            check=True,
        )
        # Publish only after encoding succeeds, without replacing an existing file.
        if os.name == "nt":
            staged.rename(output)
        else:
            os.link(staged, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New MP4 output path")
    parser.add_argument("--seconds", type=int, default=2, help="Fixture duration in whole seconds (default: 2)")
    args = parser.parse_args()
    if args.seconds < 1:
        parser.error("--seconds must be a positive whole number")
    output = args.output.absolute()
    if output.suffix.lower() != ".mp4":
        parser.error("output must end in .mp4")
    if os.path.lexists(output):
        parser.error("output already exists")
    if not output.parent.is_dir():
        parser.error("output directory does not exist")

    try:
        generate(output, args.seconds)
    except FileExistsError:
        parser.error("output already exists")
    except FileNotFoundError as error:
        if error.filename == "ffmpeg":
            parser.exit(1, "FFmpeg not found. Install it and add it to PATH.\n")
        parser.exit(1, f"Could not write fixture: {error}\n")
    except subprocess.CalledProcessError:
        parser.exit(1, "FFmpeg failed to generate fixture.\n")
    except OSError as error:
        parser.exit(1, f"Could not write fixture: {error}\n")


if __name__ == "__main__":
    main()
