# syntax=docker/dockerfile:1
# ---------------------------------------------------------------------------
# Retina AI - runs the PyQt6 desktop app inside a virtual display and streams
# it to your web browser with noVNC.  Open http://localhost:6080 after start.
# ---------------------------------------------------------------------------
FROM python:3.10-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DEBIAN_FRONTEND=noninteractive \
    DISPLAY=:99 \
    SCREEN_RESOLUTION=1600x900x24 \
    QT_QPA_PLATFORM=xcb \
    QT_X11_NO_MITSHM=1 \
    TF_CPP_MIN_LOG_LEVEL=2 \
    RETINA_KIOSK=1 \
    RETINA_DATA_DIR=/app/data

# Virtual display + VNC + web client, and the shared libraries Qt6 needs.
RUN apt-get update && apt-get install -y --no-install-recommends \
        xvfb x11vnc novnc websockify \
        libgl1 libegl1 libglib2.0-0 libfontconfig1 libfreetype6 libdbus-1-3 \
        libxkbcommon0 libxkbcommon-x11-0 libxrender1 libxi6 libsm6 libice6 \
        libxcb1 libxcb-cursor0 libxcb-icccm4 libxcb-image0 libxcb-keysyms1 \
        libxcb-randr0 libxcb-render-util0 libxcb-shape0 libxcb-xfixes0 \
        libxcb-xinerama0 libxcb-xkb1 libxcb-shm0 libx11-xcb1 \
        fonts-dejavu-core fonts-noto-color-emoji fonts-noto-core \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY models/    ./models/
COPY samples/   ./samples/
COPY retina_ai/ ./retina_ai/
COPY docker/entrypoint.sh /entrypoint.sh
COPY docker/index.html    /tmp/index.html
RUN sed -i 's/\r$//' /entrypoint.sh && chmod +x /entrypoint.sh \
    && rm -f /usr/share/novnc/index.html && mv /tmp/index.html /usr/share/novnc/index.html \
    && mkdir -p /app/data

EXPOSE 6080
VOLUME ["/app/data"]

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:6080/')" || exit 1

ENTRYPOINT ["/entrypoint.sh"]
