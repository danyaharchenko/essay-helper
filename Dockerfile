# Python HTTP server + static HTML/CSS/JS
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000 \
    DATA_DIR=/app/data

WORKDIR /app

# Install Python dependencies first for better layer caching (safe even if requirements.txt has only comments)
COPY backend/requirements.txt ./backend/requirements.txt
RUN if grep -qvE '^\s*(#|$)' backend/requirements.txt; then \
        pip install --no-cache-dir -r backend/requirements.txt; \
    fi

# Copy backend and static frontend folders
COPY backend ./backend
COPY frontend ./frontend

# Create persistent data directory and non-root user
RUN mkdir -p /app/data \
    && useradd --uid 1000 --create-home --shell /bin/bash appuser \
    && chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health')" || exit 1

WORKDIR /app/backend
CMD ["python", "server.py"]
