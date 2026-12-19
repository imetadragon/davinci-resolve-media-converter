# DaVinci Resolve Media Converter (Linux)

<img src="sample.png" alt="Screenshot" width="50%">

PyQt6 GUI for converting media codecs DaVinci Resolve on Linux struggles with (AAC audio, and H.264/H.265 in the Free version).

## Usage

- Free: Enable Re-encode Video, pick MPEG-4 or DNxHR LB/HQ, keep PCM 24-bit.
- Studio: Turn off Re-encode Video (audio-only stream copy) to convert AAC to PCM quickly.
- Output: Saved under `./output/` next to each source file.

## AppImage & Dependencies

The AppImage bundles Python, PyQt6, and `ffmpeg` (via `./vendor/ffmpeg`), so you don't need `python3-gi`, GTK4, or `libadwaita` installed. You still need FUSE to run it directly (or extract it with `--appimage-extract`):

- Ubuntu 26.04: `sudo apt install libfuse2t64`
- Fedora: `sudo dnf install fuse-libs`
- Arch: `sudo pacman -S fuse3`

## Features
- Presets: MPEG-4, DNxHR LB, DNxHR HQ, PCM 24-bit / 16-bit
- Drag-and-drop files or folders into the queue
- Overwrite prompt and partial-file cleanup on cancel
- 13 UI languages (auto-detected, EN fallback) with saved preferences
