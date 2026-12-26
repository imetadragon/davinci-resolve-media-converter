# <img src="AppDir/media-converter-for-resolve.svg" alt="Icon" width="48" align="absmiddle"> Media Converter for Resolve (Linux)



https://github.com/user-attachments/assets/47b35aea-d631-40f1-b452-4aab1cbc2ead



A GUI app for converting media codecs DaVinci Resolve on Linux struggles with (AAC audio, and H.264/H.265 in the Free version).

## Usage

- Free: Enable Re-encode Video, pick MPEG-4 or DNxHR LB/HQ, keep PCM 24-bit.
- Studio: Turn off Re-encode Video (audio-only stream copy) to convert AAC to PCM quickly.
- Output folder: choose in Encoding Settings:
  - `./output/` (default): saved in an `output` folder next to each source file.
  - Same folder: saved next to the source with `_converted` added to the name.
  - Custom: pick any folder with the folder picker.
- Queue details: each file shows its location, size, and source video/audio codecs.
- Drag a converted file from the queue into another app. Dropping it back into the queue is ignored.

## AppImage & Dependencies

- Ubuntu 26.04: `sudo apt install libfuse2t64`
- Fedora: `sudo dnf install fuse-libs`
- Arch: `sudo pacman -S fuse3`

## Features

- Presets: MPEG-4, DNxHR LB, DNxHR HQ, PCM 24-bit / 16-bit
- Output folder modes: default `./output/`, same folder with `_converted`, or custom folder
- Drag-and-drop files or folders into the queue
- Queue details: location, size, source video and audio codecs
- Overwrite prompt and partial-file cleanup on cancel
- 13 UI languages (auto-detected, EN fallback) with saved preferences
