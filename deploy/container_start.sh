#!/bin/sh
# Starts everything inside the container: the virtual screen, the page that shows it, then the app.
set -e

# A container that was stopped abruptly leaves lock files that make the browser refuse its saved profile.
rm -f "$GAJ_DATA_DIR"/browser-profile/Singleton* 2>/dev/null || true
rm -f /tmp/.X99-lock

Xvfb "$DISPLAY" -screen 0 "${GAJ_SCREEN:-1440x900x24}" -nolisten tcp &
tries=0
until [ -e /tmp/.X11-unix/X99 ]; do
    tries=$((tries + 1))
    if [ "$tries" -gt 50 ]; then echo "The virtual screen did not start." >&2; exit 1; fi
    sleep 0.1
done

# Every window fills the screen with no title bar or taskbar, so the browser uses the whole view.
mkdir -p "$HOME/.fluxbox"
printf 'session.screen0.toolbar.visible: false\n' > "$HOME/.fluxbox/init"
printf '[app] (name=.*)\n  [Maximized] {yes}\n  [Deco] {NONE}\n[end]\n' > "$HOME/.fluxbox/apps"
fluxbox >/dev/null 2>&1 &
# The screen is shared only inside the container; websockify turns it into the web page on port 6080.
x11vnc -display "$DISPLAY" -forever -shared -nopw -localhost -quiet -bg -o /tmp/x11vnc.log
websockify --web /usr/share/novnc 6080 127.0.0.1:5900 >/tmp/websockify.log 2>&1 &

cd /app/backend
exec python -m uvicorn main:app --host 0.0.0.0 --port 8765
