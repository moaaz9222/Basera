#!/usr/bin/env bash
# Starts: virtual screen (Xvfb) -> VNC server -> noVNC web client -> Retina AI app
set -euo pipefail

mkdir -p /app/data/images /app/data/reports

echo "[retina-ai] Starting virtual display ${DISPLAY} (${SCREEN_RESOLUTION})"
Xvfb "${DISPLAY}" -screen 0 "${SCREEN_RESOLUTION}" -nolisten tcp &
for _ in $(seq 1 50); do [ -e "/tmp/.X11-unix/X${DISPLAY#:}" ] && break; sleep 0.1; done

x11vnc -display "${DISPLAY}" -forever -shared -nopw -quiet -rfbport 5900 -localhost &
websockify --web /usr/share/novnc 6080 localhost:5900 >/dev/null 2>&1 &

cat <<'EOF'

  ============================================================
     Retina AI is running!
     Open your browser at:   http://localhost:6080
  ============================================================

EOF

# Keep the app alive: if the window is closed, start it again.
while true; do
    python -m retina_ai || true
    echo "[retina-ai] App exited - restarting in 2s ..."
    sleep 2
done
