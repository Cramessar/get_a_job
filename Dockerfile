# One image holds everything: the website, the server, the browser it drives, and a
# virtual screen so you can see and use that browser from your own (see deploy/README.md).

FROM node:22-bookworm-slim AS website
WORKDIR /build
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.13-slim-bookworm
ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
    DISPLAY=:99 \
    GAJ_DATA_DIR=/app/data \
    GAJ_BROWSER_VIEW_PORT=6080

# The virtual screen (Xvfb), a window manager, and the pieces that show the screen in a web page (noVNC).
# libatomic1 is needed by the tool that installs the browser.
RUN apt-get update \
    && apt-get install -y --no-install-recommends xvfb x11vnc novnc websockify fluxbox fonts-liberation libatomic1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN pip install -r requirements.txt \
    && python -m playwright install --with-deps --no-shell chromium \
    && rm -rf /var/lib/apt/lists/*

COPY backend/ ./
COPY --from=website /build/dist /app/frontend/dist
# The browser extension, which the app offers for download.
COPY extension/ /app/extension/
COPY deploy/container_start.sh /app/deploy/container_start.sh
# Local Windows builds may copy CRLF files despite Git attributes (for example, ZIP checkouts).
# A CR in the shebang makes Linux look for a nonexistent /bin/sh\r interpreter.
RUN sed -i 's/\r$//' /app/deploy/container_start.sh \
    && /bin/sh -n /app/deploy/container_start.sh

# Runs as an ordinary user, not root. /app/data is where the saved-data volume attaches.
RUN useradd --create-home --uid 1000 app \
    && mkdir -p /app/data \
    && chown -R app:app /app/data \
    && chmod +x /app/deploy/container_start.sh
USER app

EXPOSE 8765 6080
HEALTHCHECK --interval=10s --timeout=5s --start-period=30s --retries=6 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8765/api/status', timeout=4)"
CMD ["/app/deploy/container_start.sh"]
