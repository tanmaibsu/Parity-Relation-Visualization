FROM python:3.13-slim

# curl + unzip required by Reflex's bun installer script (reflex raises
# SystemPackageMissingError if unzip is absent on Linux)
RUN apt-get update && apt-get install -y --no-install-recommends \
        curl \
        unzip \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements first for layer caching
COPY parity_viz/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the parity_viz/ subdirectory (contains rxconfig.py, the Python package, assets/)
COPY parity_viz/ .

# Run reflex init at BUILD time (not runtime) so the image is self-contained:
# - Downloads bun v1.3.13 to ~/.local/share/reflex/bun/bin/bun
# - Creates .web/ and installs ~150 node_modules packages
# .dockerignore excludes any local .web/ so this always runs clean
RUN reflex init

EXPOSE 3000

# REFLEX_API_URL is baked into env.json at `reflex run` build time — the
# browser uses this to reach the backend WebSocket/API. In prod both run
# on the same port 3000. Override at runtime for remote deployments.
ENV REFLEX_API_URL=http://localhost:3000

# Prevents Vite host-check 403 errors when connecting from outside the container
ENV REFLEX_VITE_ALLOWED_HOSTS=true

# --backend-host 0.0.0.0: bind Granian to all interfaces (already the default
# in rxconfig but explicit for clarity)
# --env prod: compiles JS via bun, serves static + backend on single port via Granian
CMD ["reflex", "run", "--env", "prod", "--backend-host", "0.0.0.0"]
