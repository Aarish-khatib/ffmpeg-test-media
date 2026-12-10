# FFmpeg Test Media

Generate an MP4 fixture for testing clipping tools without downloading source footage. The clip contains a 320×240 H.264 test pattern at 30 fps and a 440 Hz AAC tone.

## Generate a fixture

Install Python 3.9 or later and put an FFmpeg build with libx264 and AAC on your PATH. In the repository checkout, run this command with a new MP4 filename in an existing directory.

```sh
python generate.py "test clip.mp4"
python generate.py "render test.mp4" --seconds 8
```

The default is two seconds. Use a longer fixture for workflows that require a minimum clip length.

A successful render publishes the MP4. An existing file at the requested path is preserved, and a failed encode leaves no MP4 at that path.

## Run the tests

With both FFmpeg and FFprobe on your PATH, run:

```sh
python -m unittest -v
```
