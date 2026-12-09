# DaVinci Resolve Media Converter (Linux)

![Screenshot](sample.png)

A lightweight GTK4/Adwaita GUI tool for converting media codecs unsupported by DaVinci Resolve on Linux (such as AAC audio and H.264/H.265 video in the Free version).

## Quick Guide

* **DaVinci Resolve Free:** Enable **Re-encode Video** and select **MPEG-4** (or **DNxHR LB/HQ**) with **PCM 24-bit** audio.
* **DaVinci Resolve Studio:** Disable **Re-encode Video** (**Audio Only** mode) to copy the video stream untouched and convert AAC audio to **PCM** in seconds.
* **Output Location:** Converted files are saved to an `./output/` subfolder inside each source file's directory.

## Dependencies

This lightweight AppImage relies on system packages instead of bundling heavy runtimes:

* **Ubuntu / Debian:**
  ```bash
  sudo apt install ffmpeg python3-gi gir1.2-gtk-4.0 gir1.2-adw-1
  ```
* **Fedora:**
  ```bash
  sudo dnf install ffmpeg python3-gobject gtk4 libadwaita
  ```
* **Arch Linux:**
  ```bash
  sudo pacman -S ffmpeg python-gobject gtk4 libadwaita
  ```

## Features

* **Video & Audio Presets:** MPEG-4, DNxHR LB, DNxHR HQ, and uncompressed PCM (24-bit / 16-bit).
* **Stream Copy Mode:** Fast audio-only transcoding without re-encoding video.
* **Batch Queue & Drag-and-Drop:** Drop individual files or entire folders directly into the window.
* **Safe Overwrite & Cancel:** Prompts before overwriting existing outputs and cleans up incomplete files if stopped.
* **Multi-Language & Persistent Settings:** Auto-detects system locale (EN, TR, DE, FR, ES, PT, IT, PL, RU, UK, ZH, JA, KO; defaults to English) and remembers your last used preferences.

## Usage & Packaging

* **Run directly:**
  ```bash
  python3 davinci-resolve-media-converter.py
  ```
* **Build AppImage** (requires `just` and `appimagetool-x86_64.AppImage`):
  ```bash
  just
  ```
