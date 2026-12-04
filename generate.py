"""Generate a synthetic audiovisual fixture for local clipping tests."""
import argparse
import subprocess
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='New MP4 output path')
    args = parser.parse_args()
    if args.output.suffix.lower() != '.mp4':
        parser.error('output must end in .mp4')
    if args.output.exists():
        parser.error('output already exists')
    try:
        subprocess.run(['ffmpeg', '-nostdin', '-n', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=size=320x240:rate=30', '-f', 'lavfi', '-i', 'sine=frequency=440:sample_rate=48000', '-t', '2', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', str(args.output.resolve())], check=True)
    except FileNotFoundError:
        parser.exit(1, 'FFmpeg not found; install it and add it to PATH.\n')
    except subprocess.CalledProcessError:
        parser.exit(1, 'FFmpeg failed to generate fixture.\n')


if __name__ == '__main__':
    main()
