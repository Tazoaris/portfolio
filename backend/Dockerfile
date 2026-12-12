FROM python:3.14-slim@sha256:03d49e06b761277805c529646a538515c22d7b1e2240fc62b704b0e027a2ae2e

# Python runtime configuration.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Create a dedicated unprivileged application user.
RUN groupadd --gid 10001 appuser \
    && useradd \
        --uid 10001 \
        --gid 10001 \
        --no-create-home \
        --home-dir /nonexistent \
        --shell /usr/sbin/nologin \
        appuser

WORKDIR /app

# Install only locked production dependencies.
COPY --chown=0:0 backend/requirements.txt /app/requirements.txt

RUN python -m pip install \
        --require-hashes \
        --only-binary=:all: \
        -r /app/requirements.txt \
    && python -m pip check \
    && python -m pip uninstall --yes pip

# Copy the backend application.
COPY --chown=0:0 backend/app/ /app/app/

# Protect application files against runtime modification.
RUN chmod 755 /app \
    && find /app/app -type d -exec chmod 755 {} + \
    && find /app/app -type f -exec chmod 644 {} + \
    && chmod 644 /app/requirements.txt

# Drop root privileges.
RUN install -d -o 10001 -g 10001 -m 700 /data

USER 10001:10001

EXPOSE 8000

# Check application health without installing curl.
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import urllib.request; r = urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=3); assert r.status == 200"]

# Start the production application server.
CMD ["python", "-m", "uvicorn", "app.main:app", \
     "--host", "0.0.0.0", \
     "--port", "8000", \
     "--workers", "1", \
     "--no-server-header", \
     "--no-access-log", \
     "--no-proxy-headers"]
