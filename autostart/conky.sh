#!/bin/sh
# Launch the Conky desktop widget after the desktop has started.
export LC_ALL=C
sleep 5
CACHE="${XDG_CACHE_HOME:-$HOME/.cache}"
mkdir -p "$CACHE"
exec 9>"$CACHE/conky-widget.lock"
flock -n 9 || exit 0
pgrep -u "$(id -u)" -x conky >/dev/null 2>&1 && exit 0
DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
[ -f "$DIR/wallpaper_accent.py" ] && python3 "$DIR/wallpaper_accent.py" || true
conky -c "$HOME/.conkyrc" -d >>"$CACHE/conky-widget.log" 2>&1 9>&-
