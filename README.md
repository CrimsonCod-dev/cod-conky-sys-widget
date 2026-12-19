# Conky Sys Widget

[![Conky 1.22.1](https://img.shields.io/badge/Conky-1.22.1-2f6f9f)](https://github.com/brndnmtthws/conky)
[![Release](https://img.shields.io/github/v/release/CrimsonCod-dev/cod-conky-sys-widget)](https://github.com/CrimsonCod-dev/cod-conky-sys-widget/releases)
[![Python 3](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Font: OFL 1.1](https://img.shields.io/badge/Font-OFL%201.1-orange.svg)](fonts/OFL.txt)
[![Platform: Linux / X11](https://img.shields.io/badge/Platform-Linux%20%2F%20X11-lightgrey)](#requirements)

A compact Linux desktop monitor for [Conky](https://github.com/brndnmtthws/conky): CPU, RAM, battery and disk at a glance, in a single dark panel whose frame and labels adapt to your wallpaper.

<p align="center">
  <img src="assets/preview.png" alt="Conky Sys Widget showing SYSTEM, CPU, RAM, BAT and DISK rows" width="480">
</p>

## Table of contents

- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Verification](#verification)
- [Configuration](#configuration)
- [How it works](#how-it-works)
- [Limitations](#limitations)
- [Troubleshooting](#troubleshooting)
- [Credits](#credits)
- [License](#license)

## Features

| Row | What it shows |
|---|---|
| **CPU** | Current usage percentage + blue bar (`${cpu}` and `${cpubar}`). |
| **RAM** | Usage percentage, used/total memory and green bar; buffers and cache are excluded (`no_buffers = true`). |
| **BAT** | Battery status and percentage (for example `discharging 79%`, `charging`, `charged`, `unknown`, `not present`) + gold bar; the first battery is detected automatically. |
| **DISK** | Used percentage, used/total space and neutral blue bar for `/`; the bar fill equals used space and always matches the number. |
| **Accent** | Frame, row labels (`CPU`, `RAM`, `BAT`, `DISK`) and the header divider take the hue of the wallpaper. Header/value text, bars and the dark background stay neutral. |

- **One process, no extras:** no Lua, no Cairo, no compositor, no `${exec}`, no root. The accent helper runs once at login.
- **Safe installation:** user-level `install.sh` backs up an existing `~/.conkyrc` to `~/.conkyrc.bak`.
- **Single autostart:** one login entry (Trinity or XDG), a `flock` lock and a per-user `pgrep` guard prevent duplicate widgets.
- **Bundled font:** JetBrainsMono Nerd Font Mono is included, so the icons work without hunting for a Nerd Font.

## Requirements

Tested on **Trinity (Q4OS) under X11** with Conky 1.22.1, Python 3.13 and Pillow 11.1.0. The XDG autostart path is intended for other X11 desktops but has not been tested there; Wayland is untested.

| Requirement | Purpose |
|---|---|
| **Conky** with Xft (`conky-std` or `conky-all`) | Draws the widget. `use_xft = true` is required; without it Nerd Font icons and the title do not render. |
| **fontconfig** (`fc-cache`, `fc-match`) | Installs and verifies the bundled font. |
| **Python 3 + Pillow** (`python3-pil`) | Optional: computes the wallpaper accent. Without Pillow the widget still runs, but the accent does not update and stays at its current color (gold after a fresh install). |
| **X11** | Window rendering. |
| `sh`, `flock`, `pgrep`, `sleep` | Autostart and duplicate guard; standard on Linux systems. |

Install the Conky and Pillow packages for your distribution:

```sh
# Debian / Q4OS / Ubuntu
sudo apt install conky-std python3-pil

# Arch
sudo pacman -S conky python-pillow

# Fedora
sudo dnf install conky python3-pillow
```

## Installation

```sh
git clone https://github.com/CrimsonCod-dev/cod-conky-sys-widget.git
cd cod-conky-sys-widget
sh install.sh
```

Log out and back in to start the widget in the top-right corner.

`install.sh` does the following:

- Saves an existing `~/.conkyrc` to `~/.conkyrc.bak` and installs the project config as `~/.conkyrc`.
- Installs the bundled font into `${XDG_DATA_HOME:-~/.local/share}/fonts` and runs `fc-cache`.
- Copies `wallpaper_accent.py` to `${XDG_DATA_HOME:-~/.local/share}/wallpaper_accent.py`.
- Installs **one** autostart entry:
  - if `~/.trinity/Autostart` exists, copies `conky.sh` and `wallpaper_accent.py` there and removes an old XDG entry;
  - otherwise creates `${XDG_CONFIG_HOME:-~/.config}/autostart/conky.desktop` and `~/.local/share/conky-widget.sh`.
- Prints installed paths and verification commands, and warns if Pillow is missing.

> [!NOTE]
> The wallpaper accent reads Trinity's `~/.trinity/share/config/kdesktoprc`. On other desktops the widget runs normally, but the accent keeps its current color.

<details>
<summary>Manual installation</summary>

**1. Copy the config and font**

```sh
[ -f ~/.conkyrc ] && cp ~/.conkyrc ~/.conkyrc.bak
cp conkyrc ~/.conkyrc
mkdir -p ~/.local/share/fonts
cp fonts/JetBrainsMonoNerdFontMono-Regular.ttf ~/.local/share/fonts/
fc-cache -f ~/.local/share/fonts
```

**2. Install one autostart entry**

For Trinity (Q4OS):

```sh
cp autostart/conky.sh ~/.trinity/Autostart/conky.sh
cp wallpaper_accent.py ~/.trinity/Autostart/wallpaper_accent.py
chmod +x ~/.trinity/Autostart/conky.sh ~/.trinity/Autostart/wallpaper_accent.py
```

For XDG desktops:

```sh
mkdir -p ~/.config/autostart
cp autostart/conky.sh ~/.local/share/conky-widget.sh
cp wallpaper_accent.py ~/.local/share/wallpaper_accent.py
chmod +x ~/.local/share/conky-widget.sh ~/.local/share/wallpaper_accent.py
```

Create `~/.config/autostart/conky.desktop` (use `$XDG_CONFIG_HOME/autostart` if that variable is set). `Exec` needs an absolute path; the quotes keep paths with spaces working:

```ini
[Desktop Entry]
Type=Application
Name=Conky widget
Comment=CPU / RAM / battery / disk monitor
Exec="/home/YOUR_USER/.local/share/conky-widget.sh"
X-GNOME-Autostart-enabled=true
```

`autostart/conky.sh` exports `LC_ALL=C`, waits 5 seconds, takes the `flock` lock, checks for a running Conky, runs `wallpaper_accent.py` from its own directory, and starts Conky with `-d`, appending output to `${XDG_CACHE_HOME:-~/.cache}/conky-widget.log`.

</details>

## Verification

Run from the cloned repository:

```sh
conky -c ~/.conkyrc -i 1 -q                 # silent, exit 0 = config OK
fc-match 'JetBrainsMono Nerd Font Mono'     # should point to the bundled TTF
pgrep -a conky                              # exactly one "conky -c ... -d" process
python3 test_wallpaper_accent.py            # accent script tests (needs Pillow)
grep -E 'color1|default_color' ~/.conkyrc   # current accent; both lines should match
tail -n 5 "${XDG_CACHE_HOME:-~/.cache}/conky-widget.log"  # recent startup/reload lines
```

## Configuration

Edit `conkyrc` for layout and colors; edit constants in `wallpaper_accent.py` for accent strength.

| Setting | Where | Default |
|---|---|---|
| Font and size | `conkyrc` → `font` | `JetBrainsMono Nerd Font Mono:size=9` |
| Accent color | `conkyrc` → `color1`, `default_color` | Rewritten by `wallpaper_accent.py` (fresh config: `c8a64a`) |
| Accent saturation and brightness | `wallpaper_accent.py` → `SATURATION`, `VALUE` | `0.55`, `0.78` |
| Bar size | `conkyrc` → `${cpubar 4,245}` and similar | 4 px high, 245 px wide |
| Window and border | `conkyrc` → `draw_borders`, `border_inner_margin`, `own_window_colour` | Four-sided border, 8 px inner margin, `#0b0d10` background |
| Position | `conkyrc` → `alignment`, `gap_x`, `gap_y` | `top_right`, 16 px gaps |
| Refresh | `conkyrc` → `update_interval`, `cpu_avg_samples`, `no_buffers` | 5 s, 1 sample, buffers excluded |
| Disk | `conkyrc` → `/` in `${fs_* /}` and `${fs_bar 4,245 /}` | Root filesystem |
| Battery | `conkyrc` → `${battery}`, `${battery_bar 4,245}` | First battery; pass an index (`${battery N}`) to pick another |

To tint the accent, `wallpaper_accent.py` reads `DeskNum` from `[Background Common]` in `~/.trinity/share/config/kdesktoprc`, takes `Wallpaper[$e]` from that `[DesktopN]` section, averages the hue of colored pixels, and writes `color1` and `default_color` atomically via `os.replace`.

## How it works

```mermaid
flowchart LR
    A[Login] --> B["conky.sh"]
    B --> C["wallpaper_accent.py"]
    C -->|"writes color1 and default_color"| D["~/.conkyrc"]
    B -->|"starts after the accent update"| E["Conky widget"]
    D --> E
```

| File | Purpose |
|---|---|
| `conkyrc` | Conky layout and colors (Lua-style `conky.config` + `conky.text`; no Lua runtime needed). |
| `wallpaper_accent.py` | Computes the wallpaper hue and updates the accent in `~/.conkyrc`. |
| `test_wallpaper_accent.py` | Unit tests for hue selection, desktop/wallpaper parsing, and safe config updates. |
| `autostart/conky.sh` | Login launcher: `LC_ALL=C`, 5 s delay, `flock` + `pgrep` duplicate guard, accent run, `conky -d` with output appended to `${XDG_CACHE_HOME:-~/.cache}/conky-widget.log`. |
| `fonts/JetBrainsMonoNerdFontMono-Regular.ttf` | Bundled icon font; license in `fonts/OFL.txt`. |
| `install.sh` | Per-user installer with config backup and single autostart entry. |
| `assets/preview.png` | Screenshot used in this README. |

## Limitations

- **`use_xft = true` is required.** Without it, Nerd Font icons and the title disappear in `conky-std` 1.22.1.
- **Active desktop only.** The accent uses the `[DesktopN]` section selected by `DeskNum`; other desktops' wallpapers are ignored.
- **Accent updates at login.** After changing the wallpaper mid-session, run the installed script manually (`python3 ~/.local/share/wallpaper_accent.py`); Conky rereads `~/.conkyrc` on change. If it does not, force a reload with `pkill -USR1 -u "$(id -u)" -x conky`. Flat, grayscale, or unreadable images keep the previous accent. The script depends on Trinity's `kdesktoprc` format.
- **`no_buffers = true` affects RAM numbers.** Conky's `mem` is close to `free` but not identical.
- **Four-sided frame.** Conky cannot disable a single side (`draw_borders` is all or nothing; `border_outer_margin = -1` has no effect).
- **No transparency.** Without a compositor, `own_window_transparent = false` + `own_window_colour` keeps the window opaque.
- **No supervisor.** If Conky exits mid-session, it does not restart until the next login.
- **Disk percentage differs from `df` on ext4.** Conky uses `(size − free) / size`; `df` accounts for reserved blocks, so it can show a few points more. The bar and the percentage in the widget always agree.
- **Battery status is not instant.** Conky refreshes battery status at most about every 29.5 seconds.
- **Locale affects decimal separators.** Autostart exports `LC_ALL=C` for a dot (`60.9GiB`); manual launches follow the system locale, which may use a comma.
- **No battery:** the BAT row shows `unknown` / `not present`, and the bar stays empty.
- **Font fallback:** if the font fails to install, icons appear as boxes; check `fc-match 'JetBrainsMono Nerd Font Mono'`.

## Troubleshooting

| Problem | What to do |
|---|---|
| Icons show as squares or the title is missing | Run `fc-match 'JetBrainsMono Nerd Font Mono'`; reinstall the font into `${XDG_DATA_HOME:-~/.local/share}/fonts` and run `fc-cache -f`; keep `use_xft = true` in `~/.conkyrc`. |
| Widget does not appear after login | Check `pgrep -a conky`; validate with `conky -c ~/.conkyrc -i 1 -q`; read `${XDG_CACHE_HOME:-~/.cache}/conky-widget.log`; verify the autostart entry exists; restore `~/.conkyrc.bak` if a manual edit broke the config. |
| Widget disappeared after updating the accent | Restart it with the installed autostart script (`~/.trinity/Autostart/conky.sh` on Trinity, `~/.local/share/conky-widget.sh` for XDG) and check `${XDG_CACHE_HOME:-~/.cache}/conky-widget.log`; with the log redirect, a config reload cannot kill Conky through a closed stderr pipe. |
| Accent stays gold or unchanged | Make sure Pillow is installed (`python3 -c 'import PIL'`); check `Wallpaper[$e]` in the active `[DesktopN]` of `~/.trinity/share/config/kdesktoprc`; run the accent script manually; flat or grayscale images keep the previous color. |
| Numbers use a comma instead of a dot | Autostart sets `LC_ALL=C`; for manual starts use `LC_ALL=C conky -c ~/.conkyrc -d`. |
| Disk percentage is lower than in `df` | Expected on ext4 because of reserved blocks; see [Limitations](#limitations). |

## Credits

- **JetBrains Mono Nerd Font Mono 3.5.1** — [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) by The JetBrains Mono Project Authors, patched by [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts), licensed under the SIL Open Font License 1.1. Full text: [`fonts/OFL.txt`](fonts/OFL.txt).
- Built for [Conky](https://github.com/brndnmtthws/conky).

## License

This project is licensed under the [MIT License](LICENSE). The bundled font is licensed separately under the [SIL Open Font License 1.1](fonts/OFL.txt).
