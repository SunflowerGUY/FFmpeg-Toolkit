# FFmpeg Toolkit 🎬🔧

**Version 11.7** (Windows) / **11.7-L** (Linux) — 9 December 2026

A Vibe Coded, feature-rich, dark-themed desktop GUI for [FFmpeg](https://ffmpeg.org) built with Python and CustomTkinter, for **Windows** and **Linux**.
Designed for content creators who work with audio editors and video editors such as [DaVinci Resolve](https://www.blackmagicdesign.com/products/davinciresolve) — fix, convert, inspect and process video files without touching the command line.

---

## 📸 Screenshot

**Main Interface — v11.7 (one Files bar for every tool)**
![Main Interface](screenshots/Screenshot-v11-7-W.png)

---

## 🆕 What's new in 11.7

- **About and "Buy us a coffee" in one window** — **Help → About FFmpeg Toolkit ☕** now has a coffee card, with a coffee cup picture and the PayPal link, built in. The separate Support window is gone.

## 🆕 What's new in 11.6

- **One Files bar for every tool** — instead of an Input File and Output File box in every tool, there is now one **Files** bar above them all. Choose (or drop) a video once, then click from tool to tool: each tool picks it up, and the **Output File** is named for the tool you're on (`Holiday [proxy].mov`, `Holiday [720p].mp4` …).
  - A name you type or browse to is kept while you stay on that tool, and comes back when you return to it.
  - Choose a different folder for the output, and the other tools save there too (for the same input file).
  - **Batch ProRes Export** and **Batch Audio Convert** turn the bar into **Folders**: **Source Folder** (it starts as your input file's folder, and is scanned straight away) and a new **Output Folder** — the `PRORES` or `CONVERTED` subfolder, as before, unless you choose another.
  - Going back to a tool that already has the file open keeps its state (trim points, preview).

## 🆕 What's new in 11.5

- **Keep the PC quick while converting** — a new tick box in Settings, on by default. FFmpeg runs at low priority and uses only 60% of the processor's threads (12 of 20 on an i7-12700F, 5 of 8 on a 4-core laptop), so other programs stay usable while a job runs. Jobs with heavy filters are just as fast; plain ones take about a fifth longer. Untick it for full speed.

## 🆕 What's new in 11.4

- **Easier colour sliders in the Basic Video Editor** — the sliders now cover just the useful range: Gamma -60 to +60, and Brightness, Contrast, Saturation, Deep blacks and Low mids -30 to +30 (they went to ±100, where the useful part was squeezed into a small stretch). Each step is a wider move of the mouse, and does the same as before.

## 🆕 What's new in 11.3

- **HDR films no longer look washed out** — Proxy Creator, Video Scaler (H.264), Basic Video Editor, Still Frame and Save Current Frame convert HDR (UHD Blu-ray HDR10, HLG) to ordinary SDR colours, as ProRes Export's "Convert to SDR" does. The Video Scaler keeps HDR when you choose H.265.
- **True colours for every video** — most films don't say which colour formula they use; the Toolkit now reads them the way players do (HD as BT.709), so the Basic Video Editor's preview and Scopes, still frames and saved files all match what you see in a player. SD video made HD gets HD colours, and full-range phone video is converted to the usual TV range.
- The log says what was done to the colours, and warns about Dolby Vision profile 5 files, which FFmpeg can't show correctly.

## 🆕 What's new in 11.2

- **Shadows in the Basic Video Editor** — two new sliders, **Deep blacks** and **Low mids**, lift or deepen just the darkest quarter or the next quarter of the picture's brightness, like DaVinci Resolve's zone controls. Black and white stay put and colours stay true; watch the bottom of the Scopes waveform as you move them.
- **A truer colour preview** — the Basic Video Editor's preview now shows Brightness at the strength it will have in the new file (it looked about 15% weaker), and no longer nudges untouched pixels, so the scopes read exactly.

## 🆕 What's new in 11.1

- **Full speed when the window is behind another** — on Windows 11, FFmpeg jobs no longer slow to a crawl when the Toolkit isn't the window in front (Windows was keeping them on the slow "efficiency" cores of newer Intel processors).
- **Audio Accessibility: sound bitrate to suit the channels** — AAC gets 128k for mono, 256k for stereo, 448k for 5.1 and 512k for 7.1, per track (5.1 used to get only 256k).
- **Audio Accessibility: cover art and fonts kept in MKV** — a film's cover picture goes into the new MKV as a proper cover attachment instead of a second video track, and MKV attachments such as subtitle fonts are kept, so styled subtitles keep their look.
- **Help windows no longer hide behind Scopes** — with the Basic Video Editor's Scopes window open, Help windows and messages now open in front of it.

## 🆕 What's new in 11.0

- **NVIDIA GPU encoding** — Proxy Creator, Video Scaler and Basic Video Editor offer **H.264 (NVIDIA GPU)** and **H.265 (NVIDIA GPU)** when your PC has an NVIDIA graphics card FFmpeg can use (checked automatically at startup). About 3× faster, with bigger files at the same quality.
- **Drag and drop** — drop a video from Explorer onto any **Input File** box to open it, or a folder onto the batch tools' source folder box.
- **Clip & Track Editor: a new Trim Video panel** — step buttons (**-10s … +10s**, one frame at a time), **Set Start Position** / **Set End Position**, a trim bar showing the part kept in green and the parts cut in yellow-and-black hazard stripes, and **Save Current Frame as Image**.
- **Better Contrast** in the Basic Video Editor: black and white stay put and the curve pivots on the video's own average level, so dark films get deeper darks and brighter lights instead of just getting darker.
- **Scopes** — tick **Show scopes** in the Basic Video Editor for a floating waveform and RGB Parade of the preview, with darkest / brightest readouts and crushed / clipped warnings.
- **Audio Accessibility: pick subtitle tracks** with a tick box each; the report lists each sound setting on its own line, which subtitles were kept, and names MP4 files as MP4 (not "QuickTime / MOV").
- **Output names in one set of brackets** — `Holiday [cropped_colour_720p].mp4` instead of `Holiday_cropped_colour_720p.mp4`.
- **A bigger window and editor preview** — the app opens 1400 px wide and the Basic Video Editor's preview is a third larger (512×384).
- **Yellow tooltips**, an **orange progress bar** while working, the **mouse wheel no longer nudges** settings sliders, and closing the app **asks first** while a job is running.

## 🆕 What's new in 10.14

- **Audio Accessibility fixes**: with **Stereo Downmix**, the new file now really is at the LUFS target you chose, and **PCM** files are no longer saved at 192 kHz (about 4× bigger than needed). See the [Changelog](#-changelog).

## 🆕 What's new in 10.13

- **Video Crop/Stretch/Resize is now the Basic Video Editor**, with colour controls beside the preview:
  - **Gamma Adjust** — Red, Green and Blue sliders that lighten (+) or darken (-) the mid-tones. **Linked** moves all three together; **Unlinked** lets you warm up or cool down the picture one colour at a time.
  - **Basics** — Brightness, Contrast and Saturation sliders (-100 Saturation gives black and white).
  - 0 means no change; double-click a slider to put it back to 0. The **After** preview shows the result, and **Reset** undoes all trimming and colour changes.
- **Run and Abort** now sit at the top right of the Options card, above the sliders.
- **"How it works"** is now an ⓘ icon next to Crop Mode / Stretch Mode that opens a pop-up.
- **Bigger window** — the app now opens at 1200×880 (smaller screens get a window that fits).

## 🆕 What's new in 10.12

- **Linux: the Clip & Track Editor preview now plays inside the app.** Before, it couldn't find the player window, so Pause and Mute didn't work. Now the video plays in the preview panel, and Pause, Mute, Pop-out and Stop all work, with no window flashing up first.
- **Windows: no more flash** — the player window no longer pops up for a moment before moving into the preview panel.
- **New Help menu** — **About** is now a small window instead of covering the whole app, and **Support FFmpeg Toolkit ☕** has a link for anyone who'd like to buy us a coffee (entirely optional).
- **App icon on every pop-up window**, instead of CustomTkinter's default icon.
- Windows and Linux version numbers now match (10.12 / 10.12-L).

## 🆕 What's new in 10.3

- **Video Crop/Stretch/Resize** (was Video Crop & Stretch) — a new **Resize** menu shrinks or enlarges the result in the same step (2160p … 360p, 50%, 25%). Cropping, stretching and resizing now happen in **one** encode, so the video is only compressed once — less quality loss than running the Video Scaler afterwards.
- **Checkerboard preview** — the preview now sits on a pale "transparent" checkerboard, like a photo editor's, so black edges and the trimmed area stand out clearly.
- **Wider sidebar**, so every tool name fits.

## 🆕 What's new in 10.2

- **New tool: Video Crop & Stretch** — removes black edges from old or badly converted video, in two modes:
  - **Stretch Mode** trims the edges and stretches the picture back to fill the frame, so the frame size stays the same (a 960×720 video stays 960×720).
  - **Crop Mode** trims the edges and the frame gets smaller (960×720 becomes 936×720).
  - Use the on-screen arrow keys or the keyboard's arrow keys: **→ / ←** trim more or less off the sides, **↑ / ↓** off the top and bottom. The picture always stays centred.
  - A live preview in a pale-blue frame (so black edges stand out), with a time slider and a **Before / After** switch.
- **Taller window** — the app now opens at 1150×845 (smaller screens get a window that fits).

## 🆕 What's new in 10.1

- **Video Scaler: new Scale slider** — with **Custom size** chosen, slide from the centre (×1, the source size) left to shrink down to ×0.3, or right to enlarge up to ×3. The width and height fill in for you, and follow when you pick another file. Typing a size or choosing a preset puts it back to ×1.
- **Video Scaler layout** — Codec and Quality now come first, with Resolution and the Scale slider together underneath.
- **Linux:** the taskbar shows **FFmpeg Toolkit** and its icon instead of "Tk".

## 🆕 What's new in 10.0

- **A new dark "dashboard" look**, matching JJ's Battery Health Analyser: deep navy background, rounded card panels (**Files**, **Options** and so on), a card-style sidebar with a blue highlight on the selected tool, and rounded status badges for FFmpeg / FFprobe.
- **Dark menu bar** — **File** and **Operations** now open dark menus (Alt+F / Alt+O still work). The log's right-click menu is dark too.
- **Clearer action buttons** — **Run** (and Inspect, Convert Selected, Trim & SAVE, Save Settings) is bright blue. **Abort** stays grey while nothing is running and turns crimson during an operation, so it's obvious when it can be used.
- **Progress bar only while working** — it no longer shows a bar when the app is idle.
- **Smarter output file names** — a name you type yourself is kept when you click away or press Run. Changing an option (e.g. the LUFS target) brings back the auto-generated name, so its tag always matches your settings.
- **Clip & Track Editor** — the Trim & SAVE and Abort buttons can no longer be squeezed out of sight by the track list.
- **The window icon is built into the EXE** — the ff logo now shows in the title bar wherever you put the EXE.

See the [Changelog](#-changelog) for the details, including the 9.3 fixes.

---

## ✨ Features

> 📂 One **Files** bar sits above every tool: choose or drag a video onto its **Input File** box once, and every tool uses it. On the two batch tools it becomes **Source Folder** and **Output Folder**.
>
> 🖱️ The sidebar scrolls vertically — if the window is smaller than the full tool list, a scrollbar appears so every item stays reachable.

### 🎥 Video

| Tool | Description |
|------|-------------|
| **Inspect File** | Employs a clean background `ffprobe` pipe to map stream properties, codecs, aspect ratio and multi-channel audio layouts without filling the log window with build noise. |
| **Remux to MP4** | Converts any video file (MKV / AVI / MOV / WMV / etc.) into an MP4 container. Copies the video track instantly with zero loss while safely transcoding audio tracks to standard AAC to prevent container crashes on raw Blu-ray audio formats. Retries with a full H.264 re-encode if the video stream copy fails. |
| **Quick Fix** | Remuxes video into a new container instantly by copying all streams without re-encoding. Fixes broken file indexing. |
| **Stubborn Fix** | Specifically optimized for DaVinci Resolve import errors. Forces a fast video stream copy but converts the audio track into uncompressed 16-bit PCM wrapped in a `.mov` container — ensuring the audio track never goes missing on the editing timeline. |
| **Fix Timestamps** | Rebuilds corrupt or missing presentation timestamps using `+genpts+igndts`, eliminating playback stuttering and audio sync drift in Resolve. |
| **Proxy Creator** | Generates lightweight, editing-optimized `.mov` proxies with Rec.709 colour tags (no washed-out gamma shift in Resolve) and uncompressed PCM audio for lag-free scrubbing. H.264 / H.265 on the CPU, or on an NVIDIA GPU when one is available. |
| **Video Scaler** | Resizes a video for sharing, uploading or saving space. Resolution presets (2160p…360p) set the *short* side so portrait phone video is handled correctly; also 50% / 25% and custom sizes, with a Scale slider (×0.3 to ×3) for custom sizes. H.264 / H.265 on the CPU, or on an NVIDIA GPU when one is available. |
| **Basic Video Editor** | Removes black edges from ill-formatted video files, and adjusts the picture's colour. **Stretch Mode** Pushes the Black Edges out-of-frame by stretching the picture. The frame's X/Y dimensions never change. **Crop Mode** Trims away the Black Edges, thus making the frame's X/Y dimensions smaller. Use the Arrow keys (on screen or on the keyboard) to trim in 2-pixel steps per side, always centred. Also incorporates a live Before / After preview on a checkerboard background. An optional **Resize** (2160p … 360p, 50%, 25%) happens in the same encode, so the video is only compressed once. **Gamma Adjust** (Red / Green / Blue, linked or unlinked) and **Basics** (Brightness / Contrast / Saturation) sliders change the colour in the same encode, shown live in the preview. Contrast pivots on the video's own average level, so dark films keep their shadows. **Show scopes** opens a waveform and RGB Parade of the preview. H.264 / H.265 on the CPU, or on an NVIDIA GPU when one is available. All audio tracks are copied untouched. |
| **ProRes Export** | Converts video to Apple ProRes (Proxy / LT / 422 / HQ / 4444 / 4444 XQ). Smart colour tagging, HDR handling (keep HLG/PQ or tone-map to SDR Rec.709), constant-frame-rate conforming for phone footage, every audio track as 24-bit PCM, and an up-front output size estimate with a free-space check. |
| **Batch ProRes Export** | The same ProRes conversion for a whole folder at once, with per-file size estimates and select all / none. Saves into a `PRORES` subfolder, or an Output Folder of your choice. |
| **Clip & Track Editor** | Losslessly cuts a section of video and/or picks which audio and subtitle tracks to keep, without re-encoding. Built-in preview player, and a **Trim Video** panel: move the position slider (or step by 10 s, 1 s or one frame, or type a time) and click **Set Start Position** / **Set End Position**; a hazard-striped bar shows what's cut. **Save Current Frame as Image** saves the picture at that point. Uses output seeking to avoid black or frozen first frames and zeroes timestamps for Resolve. |
| **Still Frame** | Extracts a frame-accurate single image from any timestamp using precise output seeking and high-quality scaling (`-sws_flags accurate_rnd+spline`). |

### 🎵 Audio

| Tool | Description |
|------|-------------|
| **Extract Audio** | Saves an audio track as a standalone file — uncompressed WAV (PCM) or AAC (`.m4a`). Pick one language track or all tracks (one file each). Surround tracks can be saved as-is, downmixed to stereo, or reduced to the dialogue (centre) channel. |
| **Strip Audio** | Removes the audio while keeping the video, cover art and subtitles intact (`-map 0:v -map 0:s?`). |
| **Audio Accessibility** | Custom-built accessibility tool for those who are hard of hearing — normalizes loudness before importing into DaVinci Resolve. Choose **Dynamic Normaliser** (`dynaudnorm`) for content-adaptive smoothing, or **Loudness Compression** (`loudnorm`) targeting **-14 LUFS** (YouTube/Spotify), **-16 LUFS** (Apple Music), **-20 LUFS** (a custom preset tuned for older film dialogue), **-23 LUFS** (Broadcast/EBU R128) or **-27 LUFS** (Netflix/Amazon). Process one language track or all of them, optionally downmix surround to a clear-dialogue stereo track, and pick **PCM** or **AAC** audio in an **MKV**, **MOV** or **MP4** container. Tick which subtitle tracks to keep. If the chosen container can't hold some of them (e.g. DVD/Blu-ray picture subtitles in MP4), you're warned **before** the run and can switch to MKV, leave out just those tracks, or cancel. Every run also writes an **`FF-Toolkit Conversion Report.txt`** documenting the input/output specs and the settings applied. |
| **Batch Audio Convert** | Bulk-converts an entire folder of files (or a single file) in the background, with live progress and case-insensitive scanning. Saves into a `CONVERTED` subfolder, or an Output Folder of your choice. |

### 💬 Subtitles

| Tool | Description |
|------|-------------|
| **Subtitles Extractor** | Saves the subtitle tracks inside a video as standalone files. Pick one track (listed with its language plus forced/SDH flags) or **All tracks** (one file each). Keep each track's original format (SRT → `.srt`, ASS → `.ass`, WebVTT → `.vtt`, MP4 `mov_text` → `.srt`) or convert text subtitles to **SRT**, **WebVTT** or **ASS**. Picture subtitles (PGS, VobSub, DVB) can't become text without OCR, so they are always saved as they are: PGS as `.sup`, VobSub and DVB as a subtitle-only Matroska file (`.mks`). |

### 🛠️ Tools

| Tool | Description |
|------|-------------|
| **Custom Command** | Build your own FFmpeg command using a checkbox builder, or type/paste any command directly. |
| **Settings** | Set the FFmpeg location, a default output folder, and remember the last-used input folder. Tick **Keep the PC quick while converting** (on by default) to keep other programs usable while FFmpeg works. |

### 📝 Output file names

When you pick an input file, the **Output File** box fills in a suggested name with a tag describing what the tool you're on does (e.g. `Movie (-23 LUFS).mkv`, `Movie [720p].mp4`; several tags share one set of brackets, as in `Movie [cropped_colour_720p].mp4`). Switch to another tool and the name changes to suit it. You can type any name you like instead:

- Your name is **kept** when you click elsewhere or press Run, and comes back if you leave the tool and return.
- If your name is in a **different folder**, the other tools put their names in that folder too.
- Changing an **option** (LUFS target, mode, codec, format, resolution…) brings back the suggested name, so the tag matches the new settings.
- Choosing a new **input file** always starts a fresh suggested name.

---

## 🖥️ Requirements

- **Windows 10/11** or **Linux** (Mint, Ubuntu, Debian and relatives)
- **FFmpeg & FFprobe**
  - Windows: place `ffmpeg.exe` and `ffprobe.exe` in the same folder as the app (or have them on your PATH)
  - Linux: installed automatically by `install.sh`
- **Python 3.10+** — only needed to run from source or build the Windows executable

> Download FFmpeg for Windows from [ffmpeg.org/download.html](https://ffmpeg.org/download.html) (e.g. the gyan.dev "essentials" build).
>
> **For NVIDIA GPU encoding**, the FFmpeg build has to suit your graphics driver. Recent builds need driver 610 or newer, which older cards (e.g. the GTX 10 series) can't get. If the GPU choices don't appear, try a slightly older build, such as the [BtbN](https://github.com/BtbN/FFmpeg-Builds) build of April 2026.

---

## 🚀 Quick Start (Windows)

### Option A — Download the portable EXE
1. Go to **Releases** (right-hand side of this page) and download `ffmpeg_toolkit_v11-7-W.exe` from the **Assets** of the latest release.
2. Put copies of `ffmpeg.exe` and `ffprobe.exe` in the same folder.
3. Double-click the EXE — no installation needed.

> In some cases a copy of FFmpeg already on your computer will be found and used.

### Option B — Build the EXE yourself
1. Download this repository (**Code → Download ZIP**) and extract it.
2. Double-click `build.bat` and, when asked, enter the number shown next to `ffmpeg_toolkit_v11-7-W.py`.
3. The finished `ffmpeg_toolkit_v11-7-W.exe` appears in the new `dist\` folder. Copy it, with `ffmpeg.exe` and `ffprobe.exe`, to any folder you like.

### Option C — Run from source
```bash
pip install -r requirements.txt
python ffmpeg_toolkit_v11-7-W.py
```

---

## 🐧 Quick Start (Linux)

Everything for Linux is in the **`TK LINUX PACKAGE`** folder.

1. Copy the `TK LINUX PACKAGE` folder to your home folder.
2. Open a terminal in that folder and run:
   ```bash
   bash install.sh
   ```
   It installs FFmpeg and Python's window toolkit (asks for your password), creates a private Python environment with CustomTkinter, Pillow and tkinterdnd2 (for drag and drop), and adds **FFmpeg Toolkit** to the applications menu and the desktop.
3. Start the app from the applications menu, the desktop icon, or:
   ```bash
   ./run.sh
   ```

**Updating an existing Linux install:** copy the new `ffmpeg_toolkit_v11-7-L.py` into the folder — no reinstall needed. From 11.7-L, copy `jj_about_coffee_ctk.py` and `cup-of-coffee.png` across too (once): Help → About needs them. `run.sh` always starts the highest-numbered version, and the title bar shows which one is running (e.g. **11.7-L**).

See [`TK LINUX PACKAGE/README.txt`](TK%20LINUX%20PACKAGE/README.txt) for troubleshooting, uninstalling and building an optional stand-alone Linux program.

---

## 📁 File Structure

```
FFmpeg-Toolkit/
├── ffmpeg_toolkit_v11-7-W.py   # The app (Windows)
├── jj_about_coffee_ctk.py       # The "Buy us a coffee" card in Help > About (keep it beside the app)
├── build.bat                    # Builds the Windows EXE with PyInstaller
├── generate_ico.py              # Regenerates app_icon.ico during the build
├── icon_source.jpg              # Artwork for the icon
├── app_icon.ico                 # Window / EXE icon (also bundled inside the EXE)
├── Ffffreddy.mp4                # Easter egg (double-click the title icon)
├── requirements.txt             # Python packages
├── LICENSE
├── README.md
├── assets/                      # Source artwork for icons embedded in the code, and the coffee cup picture
├── screenshots/                 # Images used in this README
└── TK LINUX PACKAGE/
    ├── ffmpeg_toolkit_v11-7-L.py # The app (Linux)
    ├── jj_about_coffee_ctk.py   # The coffee card in Help > About
    ├── cup-of-coffee.png        # Its coffee cup picture
    ├── install.sh               # One-time installer
    ├── run.sh                   # Launcher (always runs the newest version)
    ├── tk_app_icon.png          # Menu / desktop icon
    ├── Ffffreddy.mp4            # Easter egg
    └── README.txt               # Linux instructions
```

---

## 🧱 Built With

- [Python](https://python.org)
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) — modern dark-themed UI
- [Pillow](https://python-pillow.org) — image handling
- [tkinterdnd2](https://github.com/Eliav2/tkinterdnd2) — drag and drop
- [FFmpeg & FFprobe](https://ffmpeg.org) — the multimedia engine underneath

---

## 📜 License

MIT License — free to use, modify and distribute. See [LICENSE](LICENSE).

FFmpeg itself is not included in this repository and is covered by its own licence.

---

## 👤 Credits

**Developed by Adrian Newington** — **JELLY-JAZZ SOFTWARE** | **Coding by [Emergent.ai](https://emergent.ai)**
GitHub: [github.com/SunflowerGUY](https://github.com/SunflowerGUY)

> Built to solve real-world DaVinci Resolve audio tracking and timeline sync headaches — optimized for editors who are hard of hearing.

---

## 📝 Changelog

**v11.7 (Windows) / v11.7-L (Linux)** — 9 December 2026
- **Help > About with the coffee card built in** (the JJ About and Coffee component, `jj_about_coffee_ctk.py`): the About window keeps the app's logo, version, GitHub link, *Powered by FFmpeg* thanks and the welcome-screen tick box, and gains the "Buy us a coffee" card: the coffee cup (`cup-of-coffee.png`; clicking it opens the link too), the support words and the PayPal link. The separate **Support FFmpeg Toolkit ☕** window and its menu line are gone; the menu reads **About FFmpeg Toolkit ☕…**. The cup is packed into the EXE (`build.bat` and the spec add `cup-of-coffee.png`); from source it's read from `assets/`, and a missing cup is simply left out.

**v11.6 (Windows) / v11.6-L (Linux)** — 9 December 2026
- **One global Files bar** (`_build_global_files_bar`) above every tool, replacing the Input File / Output File boxes each tool had. Each tool registers with the bar as it's built (`_register_files_tool`): *file* tools (Input + Output File), *input* (Inspect File: Input File only) and *folder* (the two batch tools). Settings hides the bar.
- **Output names per tool**: the Output File is regenerated for the tool you switch to. A typed or browsed name is kept while you stay on the tool and put back when you return. An output in a different folder from the suggested name sets that folder for every tool's name, for that input file. Custom Command now suggests `<name> [custom].<ext>`.
- **Loaded once per tool**: a tool loads a new input file (probe, preview, tracks) when it's shown, not every tool at once. Returning to a tool that already has the file loaded keeps its state (trim points, preview). A probe that finishes after you've moved to another tool no longer changes the Output File.
- **Batch tools: Source Folder and Output Folder** in the bar. The source starts as the input file's folder (scanned straight away; Enter rescans); the Output Folder defaults to the `PRORES` / `CONVERTED` subfolder and can be changed for each tool. Their old Source Folder boxes are gone (the cards left are now **Options**).
- The bar's Browse buttons are greyed out while a job runs (drops were already refused).

**v11.5 (Windows) / v11.5-L (Linux)** — 14 November 2026 (from Little Freddy 2.6)
- **Keep the PC quick while converting** (Settings > Preferences, ticked by default, saved straight away). Every FFmpeg job (`_exec_ffmpeg_command`, ProRes Export and the batch converter) runs at below-normal priority (`nice -n 10` on Linux) and with FFmpeg's own thread options set to 60% of the PC's threads, rounded up, never fewer than 2 (`ffmpeg_threads`, `cap_threads`, `quick_pc`): `-threads` before each input, `-filter_threads`, `-filter_complex_threads`, `-threads` for the encoder, and for x265 `pools=` instead (`-threads` would raise x265's frame threads and can cost a little quality). The log shows the command as it really ran.
  - **Measured in Little Freddy** (i7-12700F, 20 threads, x264 medium): a heavy job (colour, Shadows, denoise) ran at full speed down to 10 threads; a plain 720p one at 82% on 12. Other programs ran about 56-63% slower while it worked, against 75-80% with no limit. A real 2-hour film took 4% longer.

**v11.4 (Windows) / v11.4-L (Linux)** — 21 October 2026 (from Little Freddy 2.0)
- **Basic Video Editor: colour sliders cover the useful range** (Adrian: Brightness went to 100 but the useful range is about 10, so the useful part was cramped): Gamma R/G/B -60 to +60 (were -50 to +100), Brightness, Contrast, Saturation, Deep blacks and Low mids -30 to +30 (were -100 to +100). The sliders are 136 px wide, so a step is now about 2.3 px (was 0.7). A step does what it did (`_colour_settings()` and the Shadows maths are unchanged). Saturation no longer reaches black and white (the ℹ️ help's "-100 Saturation gives black and white" replaced).

**v11.3 (Windows) / v11.3-L (Linux)** — 20 October 2026 (from Little Freddy 2.0)
- **HDR to SDR**: an HDR video (`color_transfer` smpte2084 or arib-std-b67) is converted to Rec.709 first in the Proxy Creator, the Video Scaler (H.264; H.265 keeps the HDR and its mastering data), the Basic Video Editor (save, preview and the Contrast pivot), Still Frame (save and preview) and the Clip & Track Editor's Save Current Frame and preview: `zscale` to linear light, BT.2020 to BT.709, `tonemap=hable:desat=0` (measured against VLC on Mamma Mia in Little Freddy: within a few levels; mobius was far too bright), back to BT.709, then `sidedata=mode=delete` for the mastering-display and content-light-level data (left in, a player or TV can take the new SDR file for HDR). The file is tagged `-color_primaries/-color_trc/-colorspace bt709`. Needs `zscale` and `tonemap` in the FFmpeg build (the log says if they're missing).
- **Colour formula not stated** (20 of 73 films in a collection scan, all HD): players assume BT.709 for HD and BT.601 for SD, but FFmpeg's converter assumed BT.601 for everything, so the Basic Video Editor's preview, Scopes and Gamma sliders, and still frames, showed SD colours on HD films (bars test: 4.9 levels out on average, up to 33; now 0.5). The missing labels are stated first (`setparams`, before the first `scale`, where FFmpeg converts) and the new file is labelled. The Basic Video Editor's preview now comes from FFmpeg as RGB (BMP), no wider than 1280, instead of a JPEG, whose colours are always read back as BT.601.
- **JPEG stills**: FFmpeg wrote the video's own YCbCr values into JPEGs, which every viewer reads as BT.601; Still Frame and Save Current Frame now convert to BT.601 full range, 4:4:4 (`scale=out_color_matrix=bt601:out_range=pc,format=yuvj444p`): 0.7 levels from a true BT.709 reading (was 4.8).
- **SD made HD** (Video Scaler, Basic Video Editor, taller than 576): `colorspace=all=bt709:iall=<smpte170m|bt470bg>:fast=1` after the resize; `fast=1` converts the colour formula only, as SD-to-HD conversion normally does (the full conversion clipped strong colours). The Proxy Creator, which always tags Rec.709, converts SD at any size. NTSC bars to 720p: within 1.4 levels.
- **Full range** (yuvj, `color_range` pc: phones, screen recordings): `scale=in_range=pc:out_range=tv` first, so Contrast and the Shadows act on the right scale; within 0.5 levels.
- **Log notes**: each save's log starts with what was done to the colours, and warns about Dolby Vision profile 5 (its colours can't be converted here). Interlaced video is not detected yet (Little Freddy does).

**v11.2 (Windows) / v11.2-L (Linux)** — 20 October 2026 (from Little Freddy 2.0)
- **Basic Video Editor: Shadows** (Deep blacks, Low mids, -100 to +100) in a new panel under Basics, with an ⓘ. Each slider adds a smooth bump to the luma curve in its band (Deep blacks 0-25%, `t(1-t)^3`, strongest about 6% up; Low mids 25-50%, `sin²`), zero at the band's top edge so there are no corners; black and white stay put, and each slider's full strength stays 10% short of where a shade could overtake a lighter one. It runs in the same `lutyuv` as Contrast (one LUT, after the contrast curve), and the preview applies the same formula (checked against FFmpeg on every 8-bit level: within 1 level). Reset clears them, and the output name's `colour` tag includes them.
- Basic Video Editor: **Colour preview made exact**: the preview no longer converts the picture to YCbCr and back for Contrast, Brightness, Saturation and Shadows (that round trip moved pixels by a level or two even where nothing changed, so the scopes misread: a Deep blacks lift showed "Darkest" going down). A change of brightness now adds the same amount to red, green and blue, as it does when FFmpeg changes the luma, and Saturation is a blend away from the grey of the same brightness. Checked on a frame of Death on the Nile: lifts no longer darken any pixel (41,055 did at Brightness +1, 77,686 at Deep blacks +58), and pixels the settings don't touch stay exactly as they were. **Brightness** also previewed about 15% too weak: FFmpeg's `eq` adds it in TV-range steps (256/219 as strong on screen); the preview now matches (+10: FFmpeg +14.7 levels, preview +15.0; it was +13.0).

**v11.1 (Windows) / v11.1-L (Linux)** — 20 October 2026 (from Little Freddy 2.0)
- **Full speed on Windows 11** (`full_speed()`): with the app's window behind another, Windows treated the hidden FFmpeg as background work (power throttling / EcoQoS) and kept it on the efficiency cores of Intel 12th gen and later (on an i7-12700F: 4 of 20 threads busy, about 4x slower). Each FFmpeg job now tells Windows not to (`SetProcessInformation`, ProcessPowerThrottling, execution speed off): the tools that run through `_exec_ffmpeg_command`, Batch ProRes and Batch Audio. Nothing changes on Linux.
- **Audio Accessibility, AAC by channels**: `-b:a:N` per output track by the channels it will have (2 after Stereo Downmix): mono 128k, stereo 256k, up to 5.1 448k, 7.1 512k (it was a flat 256k). The report's Output Codec line gives the rates, e.g. `AAC (Server Storage) (AAC 448 / 256 kb/s)`.
- **Audio Accessibility, covers and attachments in MKV**: copying every video stream (`-map 0:v`) turned an MP4's cover picture into a second video track in an MKV. MKV saves now map only the main picture, copy the cover out to a temporary picture and attach it (`-attach … filename=cover.jpg mimetype=image/jpeg`, the way Kodi, Plex and MKVToolNix expect), and keep MKV attachments with `-map 0:t?` (subtitle fonts were being dropped). MP4 and MOV saves keep the cover as their own cover picture, as before; attachments (fonts) can't go into MP4/MOV, and the report now says so on a new *Cover art and attachments* line. Temporary cover pictures are removed when the app closes.
- **Dialogs in front of the Scopes window**: the Basic Video Editor's Scopes window was set to stay on top of everything (`-topmost`), so Help windows, messages and file dialogs opened behind it. It now only stays above the Toolkit's own window (`transient`), and each dialog lifts itself again a moment after it appears (`_bring_to_front()`).

**v11.0 (Windows) / v11.0-L (Linux)** — 19 October 2026 (changes carried over from Little Freddy 2.0)
- **NVIDIA GPU encoding**: Proxy Creator, Video Scaler and Basic Video Editor gain the Codec choices **H.264 (NVIDIA GPU)** / **H.265 (NVIDIA GPU)** (`h264_nvenc` / `hevc_nvenc` with `-rc vbr -cq <CRF> -b:v 0` and a matching `-preset p1`–`p7`). A tiny test encode at startup (and when the FFmpeg location changes in Settings) checks whether they work; they only appear when they do. If they stop working, a menu set to one goes back to the same format on the CPU.
- **Drag and drop** (tkinterdnd2 add-on): drop a file on any Input File box (every single-file tool, Inspect File, Custom Command) to open it, as Browse would. The batch tools' source folder boxes take a dropped folder (or a dropped file's folder). The box's border turns blue during a drag; drops are refused while a job runs. Without the add-on everything else works as before. `build.bat`, `requirements.txt` and the Linux `install.sh` include it.
- **Clip & Track Editor: Trim Video panel**, replacing the two-handle range slider. A position slider with **-10s / -1s / -1f / +1f / +1s / +10s** buttons and a time box (type a time, press Enter) picks the frame shown; **Set Start Position** / **Set End Position** (or the `[` and `]` keys) trim there, and **Clear** keeps the whole video. The bar shows the part kept in green and the parts cut in yellow-and-black hazard stripes. The panel shortens its labels to fit narrower windows. **Save Current Frame as Image** saves the picture at the slider's point (PNG or JPEG, named e.g. `Holiday [frame_00-01-23_40].png`). Play starts from the slider's point when it's inside the trimmed part. Comma / full stop step a second.
- **Contrast fixed (Basic Video Editor)**: replaced `eq` contrast (a straight line about mid-grey, which on dark films acted like Brightness) with an S-curve on the luma (`lutyuv`), black and white held, pivoting on the video's average level, measured in the background when a video is opened. The preview applies the same curve.
- **Scopes (Basic Video Editor)**: **Show scopes** opens an always-on-top window over the preview with a luminance waveform, an RGB Parade, and darkest / brightest levels plus % crushed to black / clipped to white (amber at 1% or more). It measures the preview (Before or After), ignoring letterbox bars. It closes when you switch to another tool and reopens when you come back; the setting is remembered.
- **Audio Accessibility**: a tick box per subtitle track (number, language, title, format, forced/default) with All / None. If the format can't hold some ticked tracks, *No* now leaves out only those. The conversion report lists the picture (copied), the Sound settings one per line under "Sound: adjusted", and which subtitle tracks were kept.
- **Report Container line** names the real container (MP4, MOV, M4V, 3GP, MKV, WebM…) from the file's brand, instead of "QuickTime / MOV" for every MP4.
- **Output names**: tags go in one set of brackets: `Holiday [stretched_colour_720p].mkv`, `Movie [prores].mov`, `Movie [extracted_0_eng].wav`. Audio Accessibility keeps its `(-16 LUFS)` style.
- **Bigger window and preview**: the app opens 1400 px wide (1200 before; less on smaller screens), and the Basic Video Editor's preview grows from 384×288 to 512×384. The minimum window width is now 1320 px (was 950), the narrowest at which the preview, key pad and colour sliders all fit.
- **Sidebar**: Clip & Track Editor now sits directly under Basic Video Editor.
- **Close confirmation**: closing the app while a job is running asks first (Yes stops FFmpeg).
- **Look**: tooltips are yellow with black text; the progress bar is orange while working.
- **Mouse wheel** no longer moves the CRF, scale and colour sliders (the time sliders still take it).

**v10.14 (Windows) / v10.14-L (Linux)** — 13 October 2026
- **Audio Accessibility — Stereo Downmix now hits the LUFS target.** The sound is downmixed to stereo *before* it's normalised, so the new file is at the loudness you chose. Before, it was normalised as surround and then downmixed, which left it off target (a 5.1 track set to -20 LUFS came out between -18 and -25 LUFS; it now measures -20.0).
- **Audio Accessibility — PCM no longer saved at 192 kHz.** Loudness Compression made FFmpeg raise the sample rate to 192 kHz and nothing lowered it again, so PCM files came out about 4× bigger than needed. Each track is now put back to its own sample rate (48 kHz if it's unknown).

**v10.13 (Windows) / v10.13-L (Linux)** — 12 October 2026
- **Video Crop/Stretch/Resize renamed Basic Video Editor.**
- **Gamma Adjust**: Red / Green / Blue sliders from -50 to +100, with 0 a third of the way along (gamma 0.5 to 2.0). A **Linked / Unlinked** switch; linking joins the three at their average.
- **Basics**: Brightness, Contrast and Saturation sliders from -100 to +100, with 0 in the middle. Icons from the new slider artwork.
- The colour changes run in the same encode as the crop and resize (`eq` for the Basics, then `lutrgb` gamma per colour), so there's still only one generation of loss. The output is 8-bit when colour is used. The preview applies the same maths, and the output name gets `_colour`.
- Double-click a slider to reset it; **Reset** now undoes trimming and colour.
- **Abort | Run** moved to the Options card's title row; the "How it works" panel became an ⓘ pop-up; the crop controls are centred beside the preview.
- **Window** opens at 1200×880, capped to the screen height.

**v10.12 (Windows) / v10.12-L (Linux)** — 12 October 2026
- **Clip & Track Editor preview on Linux**: ffplay's window is now found, embedded in the preview panel and sent Pause / Mute keys through X11 (using Python's built-in ctypes, so there's nothing extra to install). The window is caught while ffplay still has it hidden, so it never appears on the desktop. ffplay runs with `SDL_VIDEODRIVER=x11` so this also works on Wayland desktops (via XWayland).
- **Clip & Track Editor preview on Windows**: ffplay starts off-screen, so its window no longer flashes up before it's embedded.
- **Help menu** (About moved here from File): a compact **About** window, and **Support FFmpeg Toolkit ☕** with a PayPal link. The welcome screen at startup is unchanged.
- Every pop-up window now shows the app icon on Windows.
- Fixed: if the preview player failed to start, the error message itself crashed instead of appearing in the log.
- Version numbers are now the same for Windows and Linux.
- **Linux package**: the folder is now **`TK LINUX PACKAGE`** and its icon **`tk_app_icon.png`**, so it can't clash with FFmpeg Core Tools' package. `install.sh` now installs the icon under its own name (`ffmpeg-toolkit`) in your icon theme, so the menu, desktop and taskbar always show the Toolkit's icon.

**v10.3 (Windows) / v10.4-L (Linux)** — 10 October 2026
- **Video Crop & Stretch renamed Video Crop/Stretch/Resize**, with a new **Resize** menu (Keep size, 2160p … 360p, 50%, 25%). Crop, stretch and resize run in a single encode with one scale step, so there's only one generation of quality loss. The output name gets the size tag (e.g. `_stretched_480p`), and the summary warns in amber when the result is larger than the source.
- Preview background is now a pale checkerboard (white / light grey 8 px squares) instead of pale blue.
- Sidebar widened from 190 to 205 px.

**v10.2 (Windows) / v10.3-L (Linux)** — 10 October 2026
- **New tool: Video Crop & Stretch** (under Video Scaler). Trims black edges, then either stretches the picture back to the original frame size, keeping the original pixel shape (**Stretch Mode**), or leaves the frame smaller (**Crop Mode**). On-screen arrow keys (a 90×90 key pad) and the keyboard's arrow keys stretch in 2-pixel steps per side; hold a key to repeat. Live preview in a pale-blue frame with a time slider, Before / After and Reset, plus a short "How it works" panel next to Run / Abort.
- **Window** opens at 1150×845, capped to the screen height.

**v10.1 (Windows) / v10.2-L (Linux)** — 10 October 2026
- **Video Scaler**: new **Scale** slider for custom sizes — ×1 in the centre, down to ×0.3 or up to ×3, in steps of 0.05. It fills in the width and height from the source's size and re-applies when you choose another file. It's greyed out unless Resolution is **Custom size**, and goes back to ×1 when you type a size or pick a preset.
- **Video Scaler**: the Codec / Quality row now sits above Resolution.
- The Linux taskbar fix from 10.1-L is in both versions.

**v10.1-L** — 9 October 2026 (Linux only)
- The taskbar now shows **FFmpeg Toolkit** and its icon instead of "Tk". Re-run `bash install.sh` once to update the menu entry as well.

**v10.0** — 29 September 2026
- **New look**: dark "dashboard" theme matching JJ's Battery Health Analyser — navy background, rounded card panels, card-style sidebar with a highlighted current tool, status badges, and the Segoe UI font (DejaVu Sans on Linux).
- **Dark menu bar** replacing the light Windows one: File and Operations open dark menus (Alt+F / Alt+O); the log's right-click menu is dark too.
- **Buttons**: Run-type buttons are blue; **Abort** is grey until an operation is running, then crimson. Disabled buttons look disabled.
- **Progress bar** is hidden while idle and only appears when a job is running.
- **Every tool restyled**, including the Clip & Track Editor player, Batch ProRes / Batch Audio file lists, Inspect, Custom Command, Settings, the folder browser, tooltips and the welcome screen.
- **Output names**: changing an option now brings back the auto-generated name (with the new tag, e.g. a different LUFS value); a typed name is still kept when you click away or press Run.
- **Clip & Track Editor**: fixed the Trim & SAVE and Abort buttons being squeezed out of view by the track list.
- **File > Exit** now closes the app the same way as the window's ✕ button (stops any preview playback).
- **Windows EXE**: the icon is bundled inside the EXE, so the title bar shows the ff logo instead of the default "C" icon.

**v9.3** — 29 September 2026
- **Output file name**: a name you type into the Output File box is no longer replaced by the auto-generated name when the Input box loses focus or you press Run.
- **Abort (Linux)**: fixed the app crashing when Abort was pressed — log updates from the background are now handed to the window safely, and the "Aborting…" popup always closes.
- **Audio Accessibility — subtitle check**: MP4 can't hold picture subtitles (DVD/Blu-ray), and MOV only takes its own text format. Instead of FFmpeg failing, you're now warned before the run and can switch to MKV, continue without subtitles, or cancel. The conversion report notes whether subtitles were kept.

**v9.2** — 27 September 2026
- **New: Subtitles Extractor** — save one or all subtitle tracks as standalone files, keeping the original format or converting text subtitles to SRT, WebVTT or ASS. Picture subtitles (PGS / VobSub / DVB) are saved as `.sup` / `.mks`.
- New **SUBTITLES** section in the sidebar.
- Smaller, lighter version and build date next to the app title.
- About screen now shows **JELLY-JAZZ SOFTWARE**.

**v7.0.2** — 23 September 2026
- **Audio Accessibility - Output Format Selector**:
  - Added a container picker (**MKV**, **MOV**, **MP4**) so converted files aren't locked to the source container's extension.
  - The output filename's extension now updates live as the format is changed, and MP4 output automatically remuxes subtitles to `mov_text`.
  - Added a compatibility guardrail: selecting **PCM** audio with an **MP4** container now prompts a confirmation warning, since MP4 doesn't reliably support PCM audio.
- **Audio Accessibility - Conversion Report**:
  - Every successful run now writes an `FF-Toolkit Conversion Report.txt` into the output folder, listing full input/output stream specs (container, codecs, resolution, channels, sample rate) and a summary of the settings applied.
- **Audio Accessibility - Layout Cleanup**:
  - Reworked the panel's row alignment so every label/control column lines up consistently, and moved Run/Abort next to the Audio Track row.

**v4.4** — 11 September 2026
- **Audio Accessibility Redesign**:
  - Added a new **Output Codec Toggle** to quickly swap between lossless editing formats (PCM) and server storage profiles (AAC).
  - Implemented the **Stereo Downmix (2.0)** feature to compress surround tracks and pull centre-channel dialogue forward for the hard of hearing.
  - Added a custom **-20 LUFS target loudness preset** to balance speech enhancement with cinematic dynamic range preservation.
- **DaVinci Resolve Optimization Overhaul**:
  - Upgraded **Stubborn Fix** to transcode audio into uncompressed 16-bit PCM inside a `.mov` container, fixing missing-audio timeline errors.
  - Rewrote the **Trim Clip** and **Still Frame Export** algorithms to use precise output seeking, preventing frozen or black first frames.
  - Optimized **Proxy Creator** and **ProRes Export** with precise Rec.709 colour tags, ending the washed-out gamma shift bug in Resolve.
- **Architecture & System Reliability**:
  - Replaced `ffmpeg -i` inspect logs with a lightweight **FFprobe** query to display clean stream data.
  - Fortified the **Batch Audio Convert** file scanner with case-insensitive deduplication and live output streaming to prevent interface freezing.
- Added `-hide_banner` to every tool to keep logs clear.
