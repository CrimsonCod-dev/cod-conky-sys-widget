#!/bin/sh
# Install this Conky widget for the current user. No root needed.
# Requires conky (with Xft) and fontconfig to already be installed.
set -e

SRC=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
AUTOSTART="${XDG_CONFIG_HOME:-$HOME/.config}/autostart"

command -v conky >/dev/null 2>&1 || { echo "ERROR: conky is not installed. Install conky first."; exit 1; }
command -v fc-cache >/dev/null 2>&1 || { echo "ERROR: fc-cache (fontconfig) is not installed."; exit 1; }
if ! python3 -c 'import PIL' >/dev/null 2>&1; then
    echo "WARNING: python3-pil not found; wallpaper accent script will be skipped (border stays default gold)."
fi

if [ -f "$HOME/.conkyrc" ]; then
    cp -p "$HOME/.conkyrc" "$HOME/.conkyrc.bak"
    BACKUP="$HOME/.conkyrc.bak"
else
    BACKUP="(none; no previous ~/.conkyrc)"
fi
cp "$SRC/conkyrc" "$HOME/.conkyrc"

mkdir -p "$DATA/fonts"
cp "$SRC/fonts/JetBrainsMonoNerdFontMono-Regular.ttf" "$DATA/fonts/"
fc-cache -f "$DATA/fonts" 2>/dev/null || true

cp "$SRC/autostart/conky.sh" "$DATA/conky-widget.sh"
chmod +x "$DATA/conky-widget.sh"
cp "$SRC/wallpaper_accent.py" "$DATA/wallpaper_accent.py"
chmod +x "$DATA/wallpaper_accent.py"

# Install one autostart entry: Trinity's own if present, XDG otherwise.
if [ -d "$HOME/.trinity/Autostart" ]; then
    rm -f "$AUTOSTART/conky.desktop"
    cp "$SRC/autostart/conky.sh" "$HOME/.trinity/Autostart/conky.sh"
    cp "$SRC/wallpaper_accent.py" "$HOME/.trinity/Autostart/wallpaper_accent.py"
    chmod +x "$HOME/.trinity/Autostart/conky.sh" "$HOME/.trinity/Autostart/wallpaper_accent.py"
    AUTOSTART_LINE="  trinity     -> $HOME/.trinity/Autostart/conky.sh (+ wallpaper_accent.py)"
else
    mkdir -p "$AUTOSTART"
    cat > "$AUTOSTART/conky.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Conky widget
Comment=CPU / RAM / battery / disk monitor
Exec="$DATA/conky-widget.sh"
X-GNOME-Autostart-enabled=true
EOF
    AUTOSTART_LINE="  autostart   -> $AUTOSTART/conky.desktop  (+ $DATA/conky-widget.sh)"
fi

echo "Installed:"
echo "  config      -> $HOME/.conkyrc"
echo "  backup      -> $BACKUP"
echo "  font        -> $DATA/fonts/JetBrainsMonoNerdFontMono-Regular.ttf"
echo "  accent      -> $DATA/wallpaper_accent.py"
echo "$AUTOSTART_LINE"
echo
echo "Autostart guard prevents a second instance. Verify:"
echo "  conky -c \$HOME/.conkyrc -i 1 -q   (no output, exit 0)"
echo "  pgrep -a conky                    (exactly one conky -d after login)"
